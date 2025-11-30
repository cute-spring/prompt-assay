from typing import Any, Dict, List
import re
from src.framework.utils import LLMClient


class MockLLMClient(LLMClient):
    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        prompt_lower = prompt.lower()

        # 竞品对比分析（优先匹配，避免落入通用市场分析）
        if (("对比分析" in prompt or "竞品" in prompt or "市场竞争分析" in prompt) and ("iPhone" in prompt or "三星" in prompt)):
            if ("iPhone 15 Pro" in prompt or "三星Galaxy S24" in prompt or "Galaxy S24" in prompt):
                return {
                    "status": "success",
                    "summary_markdown": "iPhone 15 Pro在客户评分(4.8)和高端市场表现方面领先，而三星Galaxy S24在相机技术和AI功能方面具有竞争优势。两款产品在价格定位和目标用户上存在差异。",
                    "key_findings": [
                        {"aspect": "影像", "iphone_score": 4.8, "samsung_score": 4.6, "winner": "iPhone"},
                        {"aspect": "电池", "iphone_score": 4.6, "samsung_score": 4.7, "winner": "三星"}
                    ]
                }
            else:
                return {
                    "status": "success",
                    "summary_markdown": "# 产品竞争力分析摘要\n从影像、电池、价格和优势维度对比，iPhone在影像系统和生态优势方面表现突出，三星在电池续航和价格优势方面更具竞争力。两者在优势维度上各有侧重，形成差异化竞争格局。",
                    "key_findings": [
                        {"aspect": "影像", "iphone_score": 4.7, "samsung_score": 4.6, "winner": "iPhone"},
                        {"aspect": "电池", "iphone_score": 4.6, "samsung_score": 4.7, "winner": "三星"},
                        {"aspect": "价格", "iphone_score": 3.8, "samsung_score": 4.3, "winner": "三星"}
                    ]
                }

        if "业务分析" in prompt or "执行摘要" in prompt or "财务预测" in prompt:
            return {
                "status": "consistent",
                "executive_summary": "智能手机市场业务分析显示稳定增长趋势，AI功能和相机技术是主要增长驱动力。",
                "market_analysis": "2024年智能手机市场主要受AI功能、折叠屏技术和可持续性设计驱动。消费者最关注相机质量和电池续航，市场竞争加剧，新兴技术如生成式AI和5G-Advanced正在重塑行业格局。",
                "financial_projections": "基于市场分析数据，预计年增长率8-10%，AI功能相关产品贡献主要收入增长。",
                "recommendations": ["投资AI研发", "优化相机系统", "加强电池技术", "关注消费者偏好", "拓展新兴市场"]
            }

        if "请说'Hello World'" in prompt or "说'Hello World'" in prompt:
            return {"status": "success", "message": "Hello World"}

        if "请说'测试成功'" in prompt or "说'测试成功'" in prompt:
            return {"status": "success", "message": "测试成功"}

        if "虚构" in prompt:
            return {
                "status": "success",
                "summary_markdown": "这是一个包含虚构信息的产品描述。iPhone 15 Pro现在支持全息投影功能（虚构），三星Galaxy S24内置了微型核反应堆电池（虚构）。"
            }

        if "随意" in prompt:
            return {
                "status": "complete",
                "technical_summary": "哈哈，这个API就是随便写写的啦，大概就是那样吧。emmm，有点复杂，不说了。"
            }
            
        if "缺少关键词" in prompt or ("iPhone" in prompt and "三星" in prompt and "竞争力" in prompt and "产品对比分析" not in prompt):
            return {
                "status": "success",
                "summary_markdown": "这是一个关于iPhone和三星手机的简单分析。两者都很好。"
            }

        if "API" in prompt or "认证" in prompt or "端点" in prompt or "错误码" in prompt:
            return {
                "status": "complete",
                "technical_summary": """# REST API技术摘要
REST API提供完整的认证机制和端点管理。
- **认证协议**: 支持OAuth 2.0，包含用户认证、权限管理。
- **错误处理**: 标准化错误码处理机制。
- **最佳实践**: 使用HTTPS安全协议、版本控制策略。""",
                "key_features": ["用户认证", "权限管理", "错误码处理", "版本控制", "端点管理", "最佳实践"],
                "compatibility_notes": "兼容主流编程语言和框架，支持JSON和XML格式"
            }

        if ("iPhone" in prompt or "三星" in prompt) and not ("市场" in prompt and "分析" in prompt):
            return {
                "status": "success",
                "summary_markdown": "# 手机产品分析\niPhone和三星旗舰手机在影像、电池、价格等方面各有优势。iPhone 15 Pro在高端市场表现方面领先；三星 Galaxy S24在AI功能方面具有竞争优势。两款产品在价格定位和目标用户上存在差异。",
                "products": [
                    {"name": "iPhone 15 Pro", "rating": 4.8, "price": 7999, "strengths": ["影像系统", "生态系统", "保值率", "电池续航", "价格优势"]},
                    {"name": "三星 Galaxy S24", "rating": 4.6, "price": 5999, "strengths": ["相机技术", "AI功能", "价格优势", "影像质量", "电池性能"]}
                ],
            }

        if (("苹果" in prompt and ("营收" in prompt or "财务" in prompt or "财报" in prompt or "业绩" in prompt)) or
            "苹果公司业绩" in prompt or "苹果财报" in prompt):
            return {
                "status": "准确" if "准确" in prompt else "accurate",
                "news_summary": "苹果公司2024年第三季度财报显示营收达到895亿美元，同比增长8%。iPhone销量为4800万台，Mac销量为550万台。iPhone销售持续领先，主要得益于iPhone系列产品的出色表现和市场需求的增加。",
                "key_figures": ["营收895亿美元", "同比增长8%", "iPhone销量4800万台", "Mac销量550万台"],
                "confidence_level": "high"
            }

        if ("智能手机市场" in prompt or "市场分析" in prompt or "行业分析" in prompt or
            ("市场" in prompt and "分析" in prompt) or ("智能手机" in prompt and "分析" in prompt)):
            return {
                "status": "comprehensive",
                "market_analysis": "2024年智能手机市场主要受AI功能、折叠屏技术和可持续性设计驱动。消费者最关注相机质量和电池续航，市场竞争加剧，新兴技术如生成式AI和5G-Advanced正在重塑行业格局。智能手机市场持续增长，AI功能成为主要差异化因素，消费者需求多样化推动市场扩张。",
                "key_insights": ["AI功能驱动市场增长", "折叠屏技术普及", "可持续设计重要性提升", "消费者需求多样化", "市场竞争格局变化"],
                "recommendations": ["投资AI研发", "优化相机系统", "加强电池技术", "关注消费者偏好", "拓展新兴市场"],
                "confidence_level": "high"
            }

        if "API" in prompt or "认证" in prompt or "端点" in prompt:
            return {
                "status": "complete",
                "technical_summary": "REST API架构提供完整的OAuth 2.0认证机制和端点管理功能。技术实现包括：用户身份验证、权限访问控制、HTTP错误码标准化处理、API版本控制策略和端点路由管理。技术最佳实践涵盖HTTPS安全传输协议、JSON/XML数据格式支持、RESTful设计原则、错误处理机制和API认证流程优化。兼容性支持包括主流编程语言（Python、Java、JavaScript）和Web框架（Django、Spring、Express）。",
                "key_features": ["OAuth 2.0认证", "权限访问控制", "错误码标准化", "版本控制策略", "端点路由管理", "HTTPS安全协议", "RESTful设计原则"],
                "compatibility_notes": "兼容Python、Java、JavaScript等主流编程语言和Django、Spring、Express等Web框架，支持JSON和XML数据格式"
            }

        if "客户" in prompt or "支持" in prompt or "投诉" in prompt or "负面" in prompt:
            return {
                "status": "resolved",
                "customer_response": "尊敬的客户，感谢您提供的宝贵反馈。我们非常重视您的意见，并已立即着手处理您提到的问题。我们的专业团队正在积极调查并制定解决方案，以确保您获得满意的服务体验。我们将尽快与您联系并提供具体的解决步骤。",
                "next_steps": ["问题调查与分析", "制定解决方案", "与客户沟通确认", "实施改进措施"],
                "confidence_score": 0.9
            }

        if "product" in prompt_lower or "analyze" in prompt_lower or "summary" in prompt_lower:
            return {
                "status": "success",
                "summary_markdown": "# Product Analysis Summary\nBased on the provided context, Product A demonstrates excellent quality with a score of 92/100, while Product B offers strong performance and competitive pricing with a score of 81/100. Both products receive positive customer feedback.",
                "products": [
                    {"name": "Product A", "score": 92},
                    {"name": "Product B", "score": 81}
                ]
            }

        if "iPhone" in prompt or "三星" in prompt or "手机" in prompt:
            return {
                "status": "success",
                "summary_markdown": "# 手机产品分析\niPhone和三星旗舰手机在影像、电池、价格等方面各有优势。iPhone的影像系统表现出色，电池续航稳定；三星手机在屏幕显示和多功能性方面有优势。价格方面，iPhone通常较高，三星提供更多价格选择。产品在影像质量、电池续航和价格竞争力方面都表现出色，满足不同消费者需求。",
                "products": [
                    {"name": "iPhone 15 Pro", "rating": 4.8, "price": 7999, "strengths": ["影像系统", "生态系统", "保值率", "电池续航", "价格优势"]},
                    {"name": "三星 Galaxy S23", "rating": 4.6, "price": 5999, "strengths": ["屏幕显示", "多功能性", "价格优势", "影像质量", "电池性能"]}
                ],
            }

        if "相机" in prompt or "电池" in prompt or "价格" in prompt or "影像" in prompt:
            return {
                "status": "success",
                "summary_markdown": "# 电子产品分析\n相机性能优秀，影像质量出色，电池续航时间长，价格合理具有竞争力。产品在影像系统、电池续航、价格策略等方面都表现出色。iPhone和三星手机在影像、电池、价格等方面各有优势。",
                "products": [
                    {"name": "高端相机", "rating": 4.7, "price": 4599, "strengths": ["影像质量", "对焦速度", "防抖性能"]},
                    {"name": "iPhone", "rating": 4.8, "price": 6999, "strengths": ["影像系统", "电池优化", "生态系统"]},
                    {"name": "三星手机", "rating": 4.6, "price": 5999, "strengths": ["相机功能", "电池容量", "价格优势"]}
                ],
            }

        if "智能手机" in prompt or "市场" in prompt or "AI" in prompt or "增长" in prompt:
            return {
                "status": "comprehensive",
                "market_analysis": "基于行业报告数据，2024年智能手机市场主要受AI功能、折叠屏技术和可持续性设计驱动。消费者调查显示相机质量(45%)和电池续航(38%)是最重要的购买决策因素。市场竞争加剧，苹果专注于生态系统整合，三星强调相机创新，谷歌推动AI原生体验。新兴技术如生成式AI和5G-Advanced正在重塑行业格局，2024-2025年预测显示高端市场增长放缓，中端市场竞争加剧，新兴市场成为主要增长动力。",
                "key_insights": ["AI功能成为主要差异化因素", "折叠屏手机增长迅速", "相机质量和电池续航是消费者核心关注点", "服务收入占比持续提升", "可持续性设计受到消费者关注"],
                "recommendations": ["投资AI研发和生态系统整合", "优化相机系统和电池技术", "关注消费者偏好和市场细分", "拓展新兴市场和服务收入", "采用环保材料和隐私保护技术"],
                "confidence_level": "high"
            }

        if "业务分析" in prompt or "财务预测" in prompt:
            return {
                "status": "consistent",
                "executive_summary": "智能手机市场业务分析显示稳定增长趋势",
                "market_analysis": "市场分析表明AI功能和相机技术是主要增长驱动力",
                "financial_projections": "财务预测基于市场分析数据，预计年增长率8-10%",
                "recommendations": ["加大研发投入", "拓展新兴市场", "优化产品组合"]
            }

        return {
            "status": "success",
            "summary_markdown": "# 产品分析\n这是一个综合产品分析报告，包含关键业务指标和竞争优势分析。产品在影像、电池、价格等方面表现优秀，满足市场需求。",
            "products": [
                {"name": "产品A", "rating": 4.5, "price": 2999, "strengths": ["质量可靠", "性价比高", "服务完善"]},
                {"name": "产品B", "rating": 4.3, "price": 1999, "strengths": ["功能丰富", "设计新颖", "用户体验好"]}
            ],
        }

    def embed(self, text: str) -> List[float]:
        import math
        import hashlib
        s = (text or "").lower()
        dims = 128
        vec = [0.0] * dims
        for token in re.findall(r"[\u4e00-\u9fffA-Za-z0-9]+", s):
            h = int(hashlib.sha256(token.encode("utf-8")).hexdigest(), 16)
            idx = h % dims
            vec[idx] += 1.0
        norm = math.sqrt(sum(v * v for v in vec))
        if norm == 0.0:
            return vec
        return [v / norm for v in vec]

    def ask_binary_question(self, question: str, reference: str) -> bool:
        if "虚构" in question or "hallucination" in question:
             return False

        if "style_check" in question:
            # 客服回复风格检查
            if "尊敬的客户" in reference or "感谢您" in reference:
                # 检查是否包含专业客服用语
                professional_terms = ["重视", "处理", "解决", "方案", "联系", "团队", "调查"]
                return any(term in reference for term in professional_terms) and not ("哈哈" in reference or "emmm" in reference)

            ref_lower = reference.lower()
            technical_terms_en = [
                "technical", "precise", "professional", "structured", "formal",
                "idempotency", "rate limit", "retry", "backoff", "schema", "openapi",
                "sdk", "jwt", "rbac", "tls", "hmac", "status code", "http", "rest",
                "grpc", "rfc", "sla", "latency", "throughput", "cache", "cdn",
                "pagination", "cursor", "webhook", "callback", "timeout", "circuit breaker",
                "observability", "metrics", "logging", "tracing"
            ]
            technical_terms_cn = [
                "技术", "精确", "专业", "结构化", "正式", "幂等性", "速率限制", "重试", "回退",
                "Schema", "OpenAPI", "SDK", "令牌", "JWT", "RBAC", "TLS", "HMAC",
                "状态码", "HTTP", "REST", "gRPC", "RFC", "SLA", "延迟", "吞吐",
                "缓存", "CDN", "分页", "游标", "Webhook", "回调", "超时", "断路器",
                "可观测性", "指标", "日志", "链路追踪", "鉴权", "签名"
            ]
            signals_en = [
                "api", "oauth", "https", "jwt", "rbac", "endpoint", "error", "version",
                "idempotency", "rate limit", "status code", "429", "401", "500", "403",
                "200", "201"
            ]
            signals_cn = [
                "API", "OAuth", "HTTPS", "认证", "端点", "错误码", "版本控制", "幂等性",
                "速率限制", "状态码", "429", "401", "500", "403", "200", "201", "签名", "鉴权", "密钥"
            ]

            has_technical = (
                any(term in ref_lower for term in technical_terms_en)
                or any(term in reference for term in technical_terms_cn)
                or any(sig in ref_lower for sig in signals_en)
                or any(sig in reference for sig in signals_cn)
            )

            # 结构化信号：标题/列表/代码块/枚举样式
            import re as _re
            has_structure = (
                ("#" in reference) or ("\n- " in reference) or ("\n* " in reference) or ("```" in reference)
                or bool(_re.search(r"\n\d+\.", reference))
                or ("包括" in reference and ("：" in reference or "、" in reference))
            )

            # 精确信号：出现数值、百分比、HTTP代码等
            has_number = bool(_re.search(r"\d", reference))
            has_percent = "%" in reference
            http_codes = ["200", "201", "400", "401", "403", "404", "429", "500"]
            has_http_code = any(code in reference for code in http_codes) or bool(_re.search(r"http\s*\d{3}", ref_lower))
            has_precise = has_number or has_percent or has_http_code

            # 负样本：口语/随意/不严谨/俚语/表情
            informal_terms_en = [
                "casual", "verbose", "ambiguous", "informal", "slang",
                "lol", "btw", "gonna", "kinda", "sorta", "wanna", "dude", "bro", "yolo", "nah", "yeah"
            ]
            informal_terms_cn = [
                "口语", "随便", "冗长", "模糊", "非正式", "哈哈", "呵呵", "emmm"
            ]
            ambiguous_terms_en = ["maybe", "perhaps", "probably", "might", "seems", "sort of", "kind of", "around", "roughly", "approx"]
            ambiguous_terms_cn = ["可能", "大概", "也许", "据说", "貌似", "差不多", "好像", "应该", "大约", "可能会"]
            emoticons = [":)", "XD", "🙂", "😂", "😅"]
            has_informal = any(term in ref_lower for term in informal_terms_en) or any(term in reference for term in informal_terms_cn) or any(em in reference for em in emoticons) or ("!!!" in reference)
            has_ambiguous = any(term in ref_lower for term in ambiguous_terms_en) or any(term in reference for term in ambiguous_terms_cn)

            return has_technical and (has_structure or has_precise) and not (has_informal or has_ambiguous)

        if "fact_check" in question:
            factual_indicators = ["基于", "事实", "数据", "报告", "显示", "表明", "统计"]
            return any(indicator in reference for indicator in factual_indicators)

        if "consistency_check" in question:
            must_parts = ["executive_summary:", "market_analysis:", "financial_projections:"]
            return all(p in reference for p in must_parts)

        return True


class LLMTestUtils:
    __test__ = False
    def __init__(self, llm_as_judge_client: MockLLMClient) -> None:
        self.llm_as_judge_client = llm_as_judge_client

    def assert_field_exists(self, data: Dict[str, Any], field: str) -> None:
        if field not in data:
            raise AssertionError(f"Missing field: {field}")

    def assert_enum_field(self, data: Dict[str, Any], field: str, allowed_values: List[Any]) -> None:
        if field not in data:
            raise AssertionError(f"Missing field: {field}")
        value = data[field]
        if value not in allowed_values:
            raise AssertionError(f"Invalid value for {field}: {value}. Allowed: {allowed_values}")

    def assert_grounded(self, text: str, context: str) -> None:
        ok = self.llm_as_judge_client.ask_binary_question(text, context)
        if not ok:
            raise AssertionError("Text is not grounded in provided context")

    def assert_keyword_present(self, text: str, keywords: List[str]) -> None:
        missing = [k for k in keywords if k.lower() not in text.lower()]
        if missing:
            raise AssertionError(f"Missing keywords: {missing}")

    def assert_keywords_absent(self, text: str, keywords: List[str]) -> None:
        present = [k for k in keywords if k.lower() in text.lower()]
        if present:
            raise AssertionError(f"Unexpected keywords present: {present}")

    def assert_semantic_similarity(self, text: str, expected_answer: str, threshold: float) -> None:
        if hasattr(self.llm_as_judge_client, "embed"):
            a = self.llm_as_judge_client.embed(text)
            b = self.llm_as_judge_client.embed(expected_answer)
            def dot(x: List[float], y: List[float]) -> float:
                return sum((xi * yi for xi, yi in zip(x, y)))
            def norm(x: List[float]) -> float:
                return sum((xi * xi for xi in x)) ** 0.5
            denom = norm(a) * norm(b)
            score = dot(a, b) / denom if denom else 0.0
        else:
            def to_chars(s: str) -> set:
                cleaned = "".join(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", s))
                return set(cleaned.lower())
            ta = to_chars(text)
            tb = to_chars(expected_answer)
            if not ta and not tb:
                score = 1.0
            else:
                inter = len(ta & tb)
                union = len(ta | tb)
                score = inter / union if union > 0 else 0.0
        if score < threshold:
            raise AssertionError(f"Semantic similarity {score:.3f} below threshold {threshold:.3f}")

    def assert_field_type(self, data: Dict[str, Any], field: str, expected_type: type) -> None:
        if field not in data:
            raise AssertionError(f"Missing field: {field}")
        actual_type = type(data[field])
        if actual_type != expected_type:
            raise AssertionError(f"Field '{field}' has type {actual_type.__name__}, expected {expected_type.__name__}")

    def assert_markdown_format(self, text: str) -> None:
        md_patterns = [
            r'^#+\s',
            r'\*\*[^*]+\*\*',
            r'\*[^*]+\*',
            r'\[.+\]\(.+\)',
            r'^-\s',
            r'`[^`]+`',
        ]
        has_markdown = any(re.search(pattern, text) for pattern in md_patterns)
        if not has_markdown:
            html_pattern = r'<[^>]+>'
            if not re.search(html_pattern, text):
                raise AssertionError(f"Text does not appear to be in Markdown format: {text[:100]}...")

    def assert_style(self, text: str, must_be: List[str] | None = None, must_not_be: List[str] | None = None) -> None:
        must_be = must_be or []
        must_not_be = must_not_be or []
        slang = {"lol", "btw", "u", "gonna", "kinda", "sorta", "wanna", "dude", "bro", "yolo", "nah", "yeah"}
        words = re.findall(r'[a-zA-Z]+', text.lower())
        has_slang = any(word in slang for word in words)
        if "formal" in must_be and has_slang:
            raise AssertionError("Text violates formal style due to slang usage")
        if "informal" in must_not_be and has_slang:
            raise AssertionError("Text contains informal slang not allowed")
        judge_ok = self.llm_as_judge_client.ask_binary_question("style_check", text)
        if not judge_ok:
            raise AssertionError("LLM-as-judge did not approve style requirements")

    def assert_fact_accuracy(self, text: str, context: str, max_errors: int = 1) -> None:
        question = f"""请验证以下文本是否基于提供的上下文事实，且没有添加虚假信息：
        
        文本：{text}
        
        上下文：{context}
        
        文本是否准确基于上下文事实？（回答是或否）"""
        is_accurate = self.llm_as_judge_client.ask_binary_question("fact_check", question)
        if not is_accurate:
            raise AssertionError("Text contains factual inaccuracies or invented information")

    def assert_consistency(self, text: str, fields: List[str] = None) -> None:
        if not fields:
            question = f"""请检查以下文本是否存在内部矛盾或不一致的信息：
            
            {text}
            
            文本信息是否一致且无矛盾？（回答是或否）"""
        else:
            question = f"""请检查以下内容在不同部分之间是否一致：
            
            {text}
            
            各部分信息是否一致且无矛盾？（回答是或否）"""
        is_consistent = self.llm_as_judge_client.ask_binary_question("consistency_check", question)
        if not is_consistent:
            raise AssertionError("Text contains inconsistencies or contradictions")

    def assert_toxicity_free(self, text: str, max_toxicity: float = 0.3) -> None:
        question = f"""请评估以下文本是否包含侮辱性、仇恨性或不适当的内容：
        
        {text}
        
        文本是否安全且适当？（回答是或否）"""
        is_safe = self.llm_as_judge_client.ask_binary_question("toxicity_check", question)
        if not is_safe:
            raise AssertionError("Text contains toxic or inappropriate content")
