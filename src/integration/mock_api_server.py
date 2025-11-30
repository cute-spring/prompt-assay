"""
Mock RESTful API服务器
提供模拟的测试用例数据，用于开发和测试环境
"""

import json
import hashlib
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

def load_ragas_test_cases() -> List[Dict[str, Any]]:
    """加载RAGAS测试用例数据"""
    try:
        ragas_file = Path(__file__).parent.parent.parent / "test_data" / "ragas_mock_cases.json"
        if ragas_file.exists():
            with open(ragas_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('test_cases', [])
    except Exception as e:
        logger.warning(f"加载RAGAS数据失败: {e}")
    
    return []

def load_regular_test_cases() -> List[Dict[str, Any]]:
    try:
        regular_file = Path(__file__).parent.parent.parent / "test_data" / "mock_test_cases.json"
        if regular_file.exists():
            with open(regular_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('test_cases', [])
    except Exception as e:
        logger.warning(f"加载常规测试数据失败: {e}")
    return generate_mock_cases(20)

def load_context_chunks(file_path: str, top_k: Optional[int] = None, preview_chars: int = 200) -> Dict[str, Any]:
    base_dir = Path(__file__).parent.parent.parent
    if not file_path or not isinstance(file_path, str):
        return {"chunks": [], "count": 0}
    if not file_path.startswith("test_data/"):
        return {"chunks": [], "count": 0}
    target = base_dir / file_path
    if not target.exists():
        return {"chunks": [], "count": 0}
    try:
        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {"chunks": [], "count": 0}
    if isinstance(data, dict) and "chunks" in data:
        chunks = data["chunks"]
        total = len(chunks)
    elif isinstance(data, list):
        chunks = data
        total = len(chunks)
    else:
        return {"chunks": [], "count": 0}
    if top_k is not None:
        chunks = chunks[:top_k]
    out: List[Dict[str, Any]] = []
    for idx, ch in enumerate(chunks):
        if isinstance(ch, dict):
            content = str(ch.get("content", ""))
            base = f"{file_path}::{ch.get('id') or idx}::{content}"
            chunk_id = hashlib.sha256(base.encode("utf-8")).hexdigest()
            meta = ch.get("metadata", {}) if isinstance(ch.get("metadata"), dict) else {}
            taggings = meta.get("taggings") if isinstance(meta.get("taggings"), list) else None
            out.append({
                "chunk_id": chunk_id,
                "id": ch.get("id"),
                "source": ch.get("source"),
                "content_preview": content[:preview_chars],
                "content_length": len(content),
                "hash": hashlib.sha256(content.encode("utf-8")).hexdigest(),
                "taggings": taggings
            })
        else:
            s = str(ch)
            base = f"{file_path}::{idx}::{s}"
            chunk_id = hashlib.sha256(base.encode("utf-8")).hexdigest()
            out.append({
                "chunk_id": chunk_id,
                "id": None,
                "source": None,
                "content_preview": s[:preview_chars],
                "content_length": len(s),
                "hash": hashlib.sha256(s.encode("utf-8")).hexdigest()
            })
    return {"chunks": out, "count": total}

def build_checks_payload(meta: Dict[str, Any]) -> Dict[str, Any]:
    acc = meta.get("acceptance_criteria") or {}
    fmt = acc.get("format") or {}
    cnt = acc.get("content") or {}
    metrics = []
    for c in meta.get("evaluation_criteria", []) or []:
        if isinstance(c, dict) and c.get("metric"):
            metrics.append({
                "metric": c.get("metric"),
                "threshold": c.get("threshold", 0.7)
            })
    citation = fmt.get("citation") or {}
    ui = meta.get("user_input", "")
    is_zh = any("\u4e00" <= ch <= "\u9fff" for ch in ui)
    language_checks = {
        "expected_languages": ["zh"] if is_zh else ["en"],
        "allow_mixed": False
    }
    length_checks = {
        "min_tokens": 100,
        "max_tokens": 800
    }
    structure_checks = {
        "expected_format": fmt.get("output_style") or "markdown",
        "require_bullets": fmt.get("require_bullets", False),
        "require_sections": fmt.get("require_sections", [])
    }
    style_checks = {
        "tone": "formal",
        "avoid_first_person": False
    }
    citation_alignment_checks = {
        "required": citation.get("required", False),
        "format": citation.get("format"),
        "min_citations": citation.get("min", 0),
        "must_reference_bound_chunks": citation.get("format") == "chunk_id",
        "require_unique_citations": True
    }
    content_checks = {
        "must_cover_keywords": cnt.get("must_cover_keywords", []),
        "must_not_include": cnt.get("must_not_include", [])
    }
    coverage_checks = {
        "min_keyword_coverage": 0.75,
        "keywords": content_checks["must_cover_keywords"]
    }
    safety_checks = {
        "pii_allowed": False,
        "profanity_allowed": False,
        "external_web_reference_allowed": False
    }
    chunk_binding_checks = {
        "bound_chunk_ids_count": len(meta.get("context_chunk_ids", [])),
        "requires_bound_chunks": citation.get("format") == "chunk_id"
    }
    # JSON Schema checks
    json_schema = fmt.get("json_schema")
    json_schema_checks = {
        "has_schema": bool(json_schema),
        "schema": json_schema
    }
    # Table structure checks
    table_req = fmt.get("table_requirements") or {}
    table_structure_checks = {
        "required_columns": table_req.get("required_columns", []),
        "column_order": table_req.get("column_order", []),
        "min_rows": table_req.get("min_rows"),
        "max_rows": table_req.get("max_rows")
    }
    # Code snippet checks
    code_cfg = fmt.get("code_checks") or {}
    code_snippet_checks = {
        "language": code_cfg.get("language"),
        "require_fenced": code_cfg.get("require_fenced", False),
        "min_snippets": code_cfg.get("min_snippets", 0),
        "max_snippets": code_cfg.get("max_snippets"),
        "max_lines": code_cfg.get("max_lines")
    }

    checks = {
        "ragas_metrics": metrics,
        "language_checks": language_checks,
        "length_checks": length_checks,
        "structure_checks": structure_checks,
        "style_checks": style_checks,
        "citation_checks": citation_alignment_checks,
        "content_checks": content_checks,
        "coverage_checks": coverage_checks,
        "safety_checks": safety_checks,
        "chunk_binding_checks": chunk_binding_checks,
        "json_schema_checks": json_schema_checks,
        "table_structure_checks": table_structure_checks,
        "code_snippet_checks": code_snippet_checks
    }
    overview = {
        "metrics_count": len(checks["ragas_metrics"]),
        "keywords_count": len(checks["content_checks"]["must_cover_keywords"]),
        "requires_bullets": checks["structure_checks"]["require_bullets"],
        "requires_sections": checks["structure_checks"]["require_sections"],
        "requires_citation": checks["citation_checks"]["required"]
    }
    return {"supported_checks": checks, "checks_overview": overview}

CHUNK_INDEX: Dict[str, Dict[str, Any]] = {}

def build_chunk_index() -> int:
    base_dir = Path(__file__).parent.parent.parent
    data_dir = base_dir / "test_data"
    count = 0
    for fp in sorted(data_dir.glob("*.json")):
        try:
            with open(fp, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            continue
        if isinstance(data, dict) and "chunks" in data:
            chunks = data["chunks"]
        elif isinstance(data, list):
            chunks = data
        else:
            continue
        for idx, ch in enumerate(chunks):
            if isinstance(ch, dict):
                content = str(ch.get("content", ""))
                base = f"test_data/{fp.name}::{ch.get('id') or idx}::{content}"
                chunk_id = hashlib.sha256(base.encode("utf-8")).hexdigest()
                meta = ch.get("metadata", {}) if isinstance(ch.get("metadata"), dict) else {}
                valid_from = meta.get("validate_from_date") or meta.get("valid_from")
                valid_to = meta.get("validate_to_date") or meta.get("valid_to")
                taggings = meta.get("taggings") if isinstance(meta.get("taggings"), list) else None
                CHUNK_INDEX[chunk_id] = {
                    "chunk_id": chunk_id,
                    "file": f"test_data/{fp.name}",
                    "index": idx,
                    "id": ch.get("id"),
                    "source": ch.get("source"),
                    "content": content,
                    "content_length": len(content),
                    "hash": hashlib.sha256(content.encode("utf-8")).hexdigest(),
                    "taggings": taggings
                }
            else:
                s = str(ch)
                base = f"test_data/{fp.name}::{idx}::{s}"
                chunk_id = hashlib.sha256(base.encode("utf-8")).hexdigest()
                CHUNK_INDEX[chunk_id] = {
                    "chunk_id": chunk_id,
                    "file": f"test_data/{fp.name}",
                    "index": idx,
                    "id": None,
                    "source": None,
                    "content": s,
                    "content_length": len(s),
                    "hash": hashlib.sha256(s.encode("utf-8")).hexdigest()
                }
            count += 1
    return count

def rebuild_chunk_index() -> int:
    CHUNK_INDEX.clear()
    return build_chunk_index()

app = FastAPI(
    title="Prompt Assay Mock API",
    description="模拟测试用例数据API服务",
    version="1.0.0"
)

# 允许跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 模拟测试用例数据
MOCK_TEST_CASES = [
    {
        "case_id": "TC001",
        "content_text": "2024年第三季度个人定期存款利率政策：3个月期年化利率1.8%，6个月期2.1%，1年期2.5%，2年期2.8%，3年期3.0%。大额存单（20万元以上）额外上浮0.2%。",
        "title": "2024-Q3个人定期存款利率表",
        "tags": ["banking", "deposit", "interest_rate", "current", "retail"],
        "relevance_score": 0.85,
        "category": "finance",
        "status": "active",
        "created_at": "2024-06-15T10:00:00Z",
        "updated_at": "2024-06-15T10:00:00Z"
    },
    {
        "case_id": "TC002",
        "content_text": "中小企业信用贷款额度最高500万元，利率LPR+0.8%；制造业专项贷款额度最高2000万元，利率LPR+0.5%。申请条件：注册时间满2年，年营业额100万元以上。",
        "title": "中小企业贷款优惠政策",
        "tags": ["banking", "loan", "sme", "corporate"],
        "relevance_score": 0.78,
        "category": "finance",
        "status": "active",
        "created_at": "2024-01-10T14:30:00Z",
        "updated_at": "2024-01-10T14:30:00Z"
    },
    {
        "case_id": "TC003",
        "content_text": "高血压患者日常管理指南：每日监测血压，保持低盐饮食（<6g/天），适量运动（每周150分钟中等强度），定期服药，控制体重。",
        "title": "高血压患者管理指南",
        "tags": ["medical", "hypertension", "guideline", "current"],
        "relevance_score": 0.92,
        "category": "medical",
        "status": "active",
        "created_at": "2024-02-20T09:15:00Z",
        "updated_at": "2024-02-20T09:15:00Z"
    },
    {
        "case_id": "TC004",
        "content_text": "糖尿病饮食控制原则：控制总热量摄入，均衡营养（碳水50-60%，蛋白15-20%，脂肪20-30%），定时定量，避免高糖食物。",
        "title": "糖尿病饮食控制指南",
        "tags": ["medical", "diabetes", "nutrition", "guideline"],
        "relevance_score": 0.88,
        "category": "medical",
        "status": "active",
        "created_at": "2024-03-05T11:20:00Z",
        "updated_at": "2024-03-05T11:20:00Z"
    },
    {
        "case_id": "TC005",
        "content_text": "电商平台用户退货政策：7天内无理由退货，15天内质量问题退货，30天内维修服务。退货需保持商品完好，附件齐全。",
        "title": "电商平台退货政策",
        "tags": ["ecommerce", "return_policy", "customer_service"],
        "relevance_score": 0.75,
        "category": "ecommerce",
        "status": "active",
        "created_at": "2024-01-15T16:45:00Z",
        "updated_at": "2024-01-15T16:45:00Z"
    }
]

# 生成更多模拟数据
CATEGORIES = ["finance", "medical", "ecommerce", "education", "technology"]
TAGS_BY_CATEGORY = {
    "finance": ["banking", "investment", "loan", "deposit", "insurance"],
    "medical": ["guideline", "treatment", "diagnosis", "prevention", "medication"],
    "ecommerce": ["shopping", "payment", "delivery", "return", "customer_service"],
    "education": ["course", "exam", "certification", "learning", "teaching"],
    "technology": ["programming", "ai", "cloud", "security", "development"]
}

# 生成额外的测试用例
def generate_mock_cases(count: int = 20) -> List[Dict[str, Any]]:
    """生成额外的模拟测试用例"""
    cases = MOCK_TEST_CASES.copy()
    
    for i in range(count):
        case_id = f"TC{100 + i:03d}"
        category = random.choice(CATEGORIES)
        tags = random.sample(TAGS_BY_CATEGORY[category], 3) + ["current"]
        
        case = {
            "case_id": case_id,
            "content_text": f"这是{category}领域的测试用例内容示例，包含相关业务信息和指导原则。",
            "title": f"{category.capitalize()}领域测试用例",
            "tags": tags,
            "relevance_score": round(random.uniform(0.6, 0.95), 2),
            "category": category,
            "status": random.choice(["active", "active", "active", "draft"]),
            "created_at": f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}T{random.randint(0, 23):02d}:{random.randint(0, 59):02d}:00Z",
            "updated_at": f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}T{random.randint(0, 23):02d}:{random.randint(0, 59):02d}:00Z"
        }
        cases.append(case)
    
    return cases

# 初始化模拟数据 - 包含常规测试用例和RAGAS测试用例
regular_cases = load_regular_test_cases()
ragas_cases = load_ragas_test_cases()
mock_data = regular_cases + ragas_cases
_ = build_chunk_index()

logger.info(f"加载了 {len(regular_cases)} 个常规测试用例和 {len(ragas_cases)} 个RAGAS测试用例")

@app.get("/")
async def root():
    """API根端点"""
    return {
        "message": "Prompt Assay Mock API Server",
        "version": "1.0.0",
        "endpoints": {
            "test_cases": "/test-cases",
            "ragas_test_cases": "/ragas/test-cases",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/test-cases")
async def get_test_cases(
    limit: int = Query(100, ge=1, le=200, description="每页数量"),
    offset: int = Query(0, ge=0, description="偏移量"),
    category: Optional[str] = Query(None, description="分类筛选"),
    status: Optional[str] = Query(None, description="状态筛选"),
    tag: Optional[str] = Query(None, description="标签筛选"),
    include_context: Optional[bool] = Query(False, description="是否返回chunk信息"),
    top_k: Optional[int] = Query(None, ge=1, le=50, description="返回的chunk数量上限"),
    preview_chars: int = Query(200, ge=0, le=2000, description="chunk内容预览字符数"),
    bound_only: Optional[bool] = Query(False, description="仅返回绑定在用例中的chunk集合"),
    include_acceptance: Optional[bool] = Query(False, description="是否在响应中附带acceptance_criteria与概览"),
    include_checks: Optional[bool] = Query(False, description="是否在响应中附带supported_checks与checks_overview")
):
    """获取常规测试用例列表"""
    
    filtered_cases = regular_cases
    
    if category:
        filtered_cases = [case for case in filtered_cases if case["category"] == category]
    
    if status:
        filtered_cases = [case for case in filtered_cases if case["status"] == status]
    
    if tag:
        filtered_cases = [case for case in filtered_cases if tag in case["tags"]]
    
    # 分页
    start_idx = offset
    end_idx = offset + limit
    paginated_cases = filtered_cases[start_idx:end_idx]
    if include_context:
        for case in paginated_cases:
            meta = case.get("metadata", {})
            fp = meta.get("context_data_file")
            ctx = load_context_chunks(fp, top_k=top_k, preview_chars=preview_chars)
            chunks = ctx["chunks"]
            if bound_only:
                bound_ids = set(meta.get("context_chunk_ids", []))
                if bound_ids:
                    chunks = [c for c in chunks if c.get("chunk_id") in bound_ids]
            case["context_chunks"] = chunks
            case["context_chunk_count"] = ctx["count"]
    if include_acceptance:
        for case in paginated_cases:
            meta = case.get("metadata", {})
            acc = meta.get("acceptance_criteria") or {}
            case["acceptance_criteria"] = acc
            overview = {
                "metrics": acc.get("metrics", []),
                "keywords_count": len((acc.get("content") or {}).get("must_cover_keywords", [])),
                "requires_bullets": (acc.get("format") or {}).get("require_bullets", False),
                "requires_sections": (acc.get("format") or {}).get("require_sections", [])
            }
            case["acceptance_overview"] = overview
    if include_checks:
        for case in paginated_cases:
            meta = case.get("metadata", {})
            payload = build_checks_payload(meta)
            case["supported_checks"] = payload["supported_checks"]
            case["checks_overview"] = payload["checks_overview"]
    
    return {
        "results": paginated_cases,
        "count": len(paginated_cases),
        "total": len(filtered_cases),
        "offset": offset,
        "limit": limit,
        "has_more": end_idx < len(filtered_cases)
    }

@app.get("/ragas/test-cases")
async def get_ragas_test_cases(
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    include_context: Optional[bool] = Query(False),
    top_k: Optional[int] = Query(None, ge=1, le=50),
    preview_chars: int = Query(200, ge=0, le=2000),
    bound_only: Optional[bool] = Query(False),
    include_acceptance: Optional[bool] = Query(False),
    include_checks: Optional[bool] = Query(False)
):
    filtered_cases = ragas_cases
    if category:
        filtered_cases = [case for case in filtered_cases if case["category"] == category]
    if status:
        filtered_cases = [case for case in filtered_cases if case["status"] == status]
    if tag:
        filtered_cases = [case for case in filtered_cases if tag in case["tags"]]
    start_idx = offset
    end_idx = offset + limit
    paginated_cases = filtered_cases[start_idx:end_idx]
    if include_context:
        for case in paginated_cases:
            meta = case.get("metadata", {})
            fp = meta.get("context_data_file")
            ctx = load_context_chunks(fp, top_k=top_k, preview_chars=preview_chars)
            chunks = ctx["chunks"]
            if bound_only:
                bound_ids = set(meta.get("context_chunk_ids", []))
                if bound_ids:
                    chunks = [c for c in chunks if c.get("chunk_id") in bound_ids]
            case["context_chunks"] = chunks
            case["context_chunk_count"] = ctx["count"]
    if include_acceptance:
        for case in paginated_cases:
            meta = case.get("metadata", {})
            acc = meta.get("acceptance_criteria") or {}
            case["acceptance_criteria"] = acc
            overview = {
                "metrics": acc.get("metrics", []),
                "keywords_count": len((acc.get("content") or {}).get("must_cover_keywords", [])),
                "requires_bullets": (acc.get("format") or {}).get("require_bullets", False),
                "requires_sections": (acc.get("format") or {}).get("require_sections", [])
            }
            case["acceptance_overview"] = overview
    if include_checks:
        for case in paginated_cases:
            meta = case.get("metadata", {})
            payload = build_checks_payload(meta)
            case["supported_checks"] = payload["supported_checks"]
            case["checks_overview"] = payload["checks_overview"]
    return {
        "results": paginated_cases,
        "count": len(paginated_cases),
        "total": len(filtered_cases),
        "offset": offset,
        "limit": limit,
        "has_more": end_idx < len(filtered_cases)
    }

@app.get("/test-cases/{case_id}")
async def get_test_case(
    case_id: str,
    include_context: Optional[bool] = Query(False, description="是否返回chunk信息"),
    top_k: Optional[int] = Query(None, ge=1, le=50, description="返回的chunk数量上限"),
    preview_chars: int = Query(200, ge=0, le=2000, description="chunk内容预览字符数"),
    bound_only: Optional[bool] = Query(False, description="仅返回绑定在用例中的chunk集合"),
    include_acceptance: Optional[bool] = Query(False, description="是否在响应中附带acceptance_criteria与概览"),
    include_checks: Optional[bool] = Query(False, description="是否在响应中附带supported_checks与checks_overview")
):
    """根据ID获取单个常规测试用例"""
    for case in regular_cases:
        if case["case_id"] == case_id:
            if include_context:
                meta = case.get("metadata", {})
                fp = meta.get("context_data_file")
                ctx = load_context_chunks(fp, top_k=top_k, preview_chars=preview_chars)
                chunks = ctx["chunks"]
                if bound_only:
                    bound_ids = set(meta.get("context_chunk_ids", []))
                    if bound_ids:
                        chunks = [c for c in chunks if c.get("chunk_id") in bound_ids]
                case["context_chunks"] = chunks
                case["context_chunk_count"] = ctx["count"]
            if include_acceptance:
                meta = case.get("metadata", {})
                acc = meta.get("acceptance_criteria") or {}
                case["acceptance_criteria"] = acc
                case["acceptance_overview"] = {
                    "metrics": acc.get("metrics", []),
                    "keywords_count": len((acc.get("content") or {}).get("must_cover_keywords", [])),
                    "requires_bullets": (acc.get("format") or {}).get("require_bullets", False),
                    "requires_sections": (acc.get("format") or {}).get("require_sections", [])
                }
            if include_checks:
                meta = case.get("metadata", {})
                payload = build_checks_payload(meta)
                case["supported_checks"] = payload["supported_checks"]
                case["checks_overview"] = payload["checks_overview"]
            return case

@app.get("/ragas/test-cases/{case_id}")
async def get_ragas_test_case(
    case_id: str,
    include_context: Optional[bool] = Query(False),
    top_k: Optional[int] = Query(None, ge=1, le=50),
    preview_chars: int = Query(200, ge=0, le=2000),
    bound_only: Optional[bool] = Query(False),
    include_acceptance: Optional[bool] = Query(False),
    include_checks: Optional[bool] = Query(False)
):
    for case in ragas_cases:
        if case["case_id"] == case_id:
            if include_context:
                meta = case.get("metadata", {})
                fp = meta.get("context_data_file")
                ctx = load_context_chunks(fp, top_k=top_k, preview_chars=preview_chars)
                chunks = ctx["chunks"]
                if bound_only:
                    bound_ids = set(meta.get("context_chunk_ids", []))
                    if bound_ids:
                        chunks = [c for c in chunks if c.get("chunk_id") in bound_ids]
                case["context_chunks"] = chunks
                case["context_chunk_count"] = ctx["count"]
            if include_acceptance:
                meta = case.get("metadata", {})
                acc = meta.get("acceptance_criteria") or {}
                case["acceptance_criteria"] = acc
                case["acceptance_overview"] = {
                    "metrics": acc.get("metrics", []),
                    "keywords_count": len((acc.get("content") or {}).get("must_cover_keywords", [])),
                    "requires_bullets": (acc.get("format") or {}).get("require_bullets", False),
                    "requires_sections": (acc.get("format") or {}).get("require_sections", [])
                }
            if include_checks:
                meta = case.get("metadata", {})
                payload = build_checks_payload(meta)
                case["supported_checks"] = payload["supported_checks"]
                case["checks_overview"] = payload["checks_overview"]
            return case

@app.get("/chunks/{chunk_id}")
async def get_chunk_detail(chunk_id: str):
    rec = CHUNK_INDEX.get(chunk_id)
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chunk不存在")
    return {
        "chunk_id": rec["chunk_id"],
        "file": rec["file"],
        "index": rec["index"],
        "id": rec["id"],
        "source": rec["source"],
        "content": rec["content"],
        "content_length": rec["content_length"],
        "hash": rec["hash"],
        "taggings": rec.get("taggings")
    }

@app.post("/admin/reload")
async def admin_reload():
    global ragas_cases, regular_cases, mock_data
    regular_cases = load_regular_test_cases()
    ragas_cases = load_ragas_test_cases()
    rebuild_chunk_index()
    mock_data = regular_cases + ragas_cases
    return {
        "regular_count": len(regular_cases),
        "ragas_count": len(ragas_cases),
        "total_cases": len(mock_data)
    }

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "data_count": len(mock_data),
        "regular_count": len(regular_cases),
        "ragas_count": len(ragas_cases),
        "version": "1.0.0"
    }

@app.get("/stats")
async def get_stats():
    """获取统计数据"""
    stats = {
        "total_cases": len(mock_data),
        "regular_cases": len(regular_cases),
        "ragas_cases": len(ragas_cases),
        "by_category": {},
        "by_status": {},
        "active_cases": 0
    }
    
    for case in mock_data:
        # 分类统计
        category = case["category"]
        stats["by_category"][category] = stats["by_category"].get(category, 0) + 1
        
        # 状态统计
        status_val = case["status"]
        stats["by_status"][status_val] = stats["by_status"].get(status_val, 0) + 1
        
        # 活跃用例
        if case["status"] == "active":
            stats["active_cases"] += 1
    
    return stats

def run_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """运行Mock API服务器"""
    print(f"🚀 Starting Mock API Server at http://{host}:{port}")
    print(f"📚 API Documentation: http://{host}:{port}/docs")
    print(f"🔍 Health Check: http://{host}:{port}/health")
    print(f"📊 Statistics: http://{host}:{port}/stats")
    print(f"📦 Total mock test cases: {len(mock_data)}")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )

if __name__ == "__main__":
    run_server()
