#!/usr/bin/env python3
"""
加载RAGAS测试用例并转换为Mock API数据格式
"""

import yaml
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import glob
import hashlib
import re

def compute_chunk_ids(file_path: str, top_k: Optional[int] = None) -> List[str]:
    """根据上下文文件生成稳定的chunk_id集合，算法与服务端一致"""
    if not file_path or not isinstance(file_path, str):
        return []
    if not file_path.startswith("test_data/"):
        return []
    base_dir = Path(__file__).parent.parent
    target = base_dir / file_path
    if not target.exists():
        return []
    try:
        with open(target, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception:
        return []
    if isinstance(data, dict) and 'chunks' in data:
        chunks = data['chunks']
    elif isinstance(data, list):
        chunks = data
    else:
        return []
    if top_k is not None:
        chunks = chunks[:top_k]
    ids: List[str] = []
    for idx, ch in enumerate(chunks):
        if isinstance(ch, dict):
            content = str(ch.get('content', ''))
            base = f"{file_path}::{ch.get('id') or idx}::{content}"
            chunk_id = hashlib.sha256(base.encode('utf-8')).hexdigest()
            ids.append(chunk_id)
        else:
            s = str(ch)
            base = f"{file_path}::{idx}::{s}"
            chunk_id = hashlib.sha256(base.encode('utf-8')).hexdigest()
            ids.append(chunk_id)
    return ids

def _extract_tokens(text: str) -> List[str]:
    if not text:
        return []
    tokens = re.findall(r"[A-Za-z0-9_./:+-]+|[\u4e00-\u9fff]{2,}", text)
    stop = set(["的","和","与","及","等","是","在","为","并","或","包括","采用","支持","功能","进行","使用","接口","配置","测试","上下文","系统","项目"])
    out = []
    for t in tokens:
        if len(t) < 2:
            continue
        if t in stop:
            continue
        out.append(t)
    return out

def derive_keywords(case_data: Dict[str, Any], base_dir: Path) -> List[str]:
    ctx_strs: List[str] = []
    # from evaluation_criteria.context
    for c in case_data.get('evaluation_criteria', []) or []:
        if isinstance(c, dict) and c.get('context'):
            ctx_strs.append(str(c['context']))
    # from context_data_file chunks
    cdf = case_data.get('context_data_file') or case_data.get('metadata', {}).get('context_data_file')
    try:
        if cdf and isinstance(cdf, str) and cdf.startswith('test_data/'):
            target = base_dir / cdf
            if target.exists():
                with open(target, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                chunks = data.get('chunks') if isinstance(data, dict) else (data if isinstance(data, list) else [])
                for ch in chunks[:5]:
                    if isinstance(ch, dict) and ch.get('content'):
                        ctx_strs.append(str(ch['content']))
                    elif isinstance(ch, str):
                        ctx_strs.append(ch)
    except Exception:
        pass
    # user_input as hint
    if case_data.get('user_input'):
        ctx_strs.append(str(case_data['user_input']))
    # tokenize and count
    freq: Dict[str, int] = {}
    for s in ctx_strs:
        for t in _extract_tokens(s):
            freq[t] = freq.get(t, 0) + 1
    # prefer known security/tech tokens to bubble up
    boost = {"TLS": 3, "TLS1.3": 3, "JWT": 3, "RBAC": 3, "GDPR": 3, "ISO27001": 3, "审计日志": 3}
    for k, b in boost.items():
        if k in freq:
            freq[k] += b
    # sort by freq desc then alpha
    sorted_tokens = sorted(freq.items(), key=lambda x: (-x[1], x[0]))
    return [t for t, _ in sorted_tokens[:8]]

def update_yaml_acceptance_criteria(ragas_dir: Path):
    base_dir = ragas_dir.parent.parent  # repo root
    yaml_files: List[Path] = []
    for pattern in ["**/*.yaml", "**/*.yml"]:
        yaml_files.extend(ragas_dir.glob(pattern))
    for yf in yaml_files:
        try:
            with open(yf, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}
            if 'acceptance_criteria' not in data or not data.get('acceptance_criteria'):
                kws = derive_keywords(data, base_dir)
                acc = {
                    'format': {
                        'output_style': 'markdown',
                        'require_bullets': True,
                        'require_sections': ['概述','措施','参考'],
                        'citation': {'required': True, 'min': 2, 'format': 'chunk_id'}
                    },
                    'content': {
                        'must_cover_keywords': kws,
                        'must_not_include': []
                    },
                    'metrics': [
                        {'metric': c.get('metric'), 'min_score': c.get('threshold', 0.7)}
                        for c in (data.get('evaluation_criteria') or [])
                        if isinstance(c, dict) and c.get('metric')
                    ]
                }
                data['acceptance_criteria'] = acc
                with open(yf, 'w', encoding='utf-8') as f:
                    yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)
                print(f"✅ 更新占位 acceptance_criteria: {yf}")
        except Exception as e:
            print(f"⚠️ 更新 {yf} 失败: {e}")

def load_ragas_test_cases() -> List[Dict[str, Any]]:
    """加载所有RAGAS测试用例"""
    ragas_cases = []
    
    # RAGAS测试用例目录
    ragas_dir = Path(__file__).parent.parent / "test_cases" / "ragas"
    
    # 查找所有YAML文件
    yaml_files = []
    for pattern in ["**/*.yaml", "**/*.yml"]:
        yaml_files.extend(ragas_dir.glob(pattern))
    
    print(f"找到 {len(yaml_files)} 个RAGAS测试用例文件")
    
    for yaml_file in yaml_files:
        try:
            with open(yaml_file, 'r', encoding='utf-8') as f:
                case_data = yaml.safe_load(f)
                
                # 转换为Mock API格式
                mock_case = {
                    "case_id": case_data.get('test_id', ''),
                    "title": case_data.get('description', ''),
                    "content_text": f"用户输入: {case_data.get('user_input', '')}\n系统提示: {case_data.get('system_prompt', '')}",
                    "tags": ["ragas", "llm_testing"],
                    "relevance_score": 0.85,
                    "category": "ragas",
                    "status": "active",
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-01T00:00:00Z",
                    "metadata": {
                        "target_model": case_data.get('target_model', ''),
                        "judge_model": case_data.get('judge_model', ''),
                        "embedding_model": case_data.get('embedding_model', ''),
                        "user_input": case_data.get('user_input', ''),
                        "system_prompt": case_data.get('system_prompt', ''),
                        "user_instruction_prompt": case_data.get('user_instruction_prompt', ''),
                        "context_data_file": case_data.get('context_data_file', ''),
                        "evaluation_criteria": case_data.get('evaluation_criteria', []),
                        "source_file": str(yaml_file.relative_to(Path(__file__).parent.parent))
                    }
                }

                # 为该测试用例生成并绑定chunk集合（默认绑定全部，以确保可复现）
                cdf = mock_case["metadata"].get("context_data_file")
                if cdf:
                    bound_ids = compute_chunk_ids(cdf, top_k=None)
                    mock_case["metadata"]["context_chunk_ids"] = bound_ids

                # 设置用户期望满足条件（acceptance_criteria）
                evals = mock_case["metadata"].get("evaluation_criteria", [])
                metrics = []
                for c in evals:
                    if isinstance(c, dict) and c.get("metric"):
                        metrics.append({
                            "metric": c.get("metric"),
                            "min_score": c.get("threshold", 0.7)
                        })
                acceptance = case_data.get('acceptance_criteria') or {"metrics": metrics}
                # 标准化format字段，为后续checks提供声明入口
                fmt = acceptance.get('format') or {}
                if 'json_schema' not in fmt:
                    fmt['json_schema'] = None
                if 'table_requirements' not in fmt:
                    fmt['table_requirements'] = {
                        'required_columns': [],
                        'column_order': [],
                        'min_rows': None,
                        'max_rows': None
                    }
                if 'code_checks' not in fmt:
                    fmt['code_checks'] = {
                        'language': None,
                        'require_fenced': False,
                        'min_snippets': 0,
                        'max_snippets': None,
                        'max_lines': None
                    }
                acceptance['format'] = fmt
                mock_case["metadata"]["acceptance_criteria"] = acceptance
                
                # 根据测试类型添加额外标签
                if "positive" in str(yaml_file):
                    mock_case["tags"].append("positive")
                    mock_case["tags"].append("high_score")
                elif "negative" in str(yaml_file):
                    mock_case["tags"].append("negative")
                    mock_case["tags"].append("low_score")
                    mock_case["relevance_score"] = 0.4  # 负面用例分数较低
                elif "boundary" in str(yaml_file):
                    mock_case["tags"].append("boundary")
                    mock_case["tags"].append("edge_case")
                
                # 添加指标标签
                if "evaluation_criteria" in case_data:
                    for criteria in case_data["evaluation_criteria"]:
                        if "metric" in criteria:
                            mock_case["tags"].append(f"metric_{criteria['metric']}")
                
                ragas_cases.append(mock_case)
                
        except Exception as e:
            print(f"加载文件 {yaml_file} 时出错: {e}")
    
    return ragas_cases

def save_ragas_mock_data(cases: List[Dict[str, Any]]):
    """保存RAGAS Mock数据"""
    output_file = Path(__file__).parent.parent / "test_data" / "ragas_mock_cases.json"
    
    data = {
        "test_cases": cases,
        "metadata": {
            "total_count": len(cases),
            "positive_cases": len([c for c in cases if "positive" in c["tags"]]),
            "negative_cases": len([c for c in cases if "negative" in c["tags"]]),
            "boundary_cases": len([c for c in cases if "boundary" in c["tags"]]),
            "metrics": list(set(
                tag.replace("metric_", "") 
                for case in cases 
                for tag in case["tags"] 
                if tag.startswith("metric_")
            )),
            "generated_at": "2024-08-15T10:00:00Z",
            "version": "1.0.0"
        }
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已保存 {len(cases)} 个RAGAS测试用例到 {output_file}")

def main():
    """主函数"""
    print("🤖 加载RAGAS测试用例...")
    
    # 先批量更新 YAML 的占位 acceptance_criteria
    ragas_dir = Path(__file__).parent.parent / "test_cases" / "ragas"
    update_yaml_acceptance_criteria(ragas_dir)

    ragas_cases = load_ragas_test_cases()
    
    if ragas_cases:
        print(f"✅ 成功加载 {len(ragas_cases)} 个RAGAS测试用例")
        
        # 统计信息
        positive_count = len([c for c in ragas_cases if "positive" in c["tags"]])
        negative_count = len([c for c in ragas_cases if "negative" in c["tags"]])
        boundary_count = len([c for c in ragas_cases if "boundary" in c["tags"]])
        
        print(f"  正面用例: {positive_count}")
        print(f"  负面用例: {negative_count}")
        print(f"  边界用例: {boundary_count}")
        
        # 保存数据
        save_ragas_mock_data(ragas_cases)
        
        # 显示前几个用例
        print("\n📋 示例用例:")
        for case in ragas_cases[:3]:
            print(f"  - {case['case_id']}: {case['title']}")
            print(f"    标签: {case['tags']}")
            print(f"    分数: {case['relevance_score']}")
            print()
    else:
        print("❌ 未找到RAGAS测试用例")

if __name__ == "__main__":
    main()
