#!/usr/bin/env python3

import sys
sys.path.insert(0, '/Users/gavinzhang/prompt-assay/src')

from testing.mock_llm import MockLLMClient

# Test TC001 prompt
tc001_prompt = """你是一名电商产品分析师。基于提供的产品信息，生成JSON格式的分析报告：
{
  "status": "success" or "failure",
  "summary_markdown": "产品竞争力分析摘要",
  "products": [
    {"name": "产品名称", "rating": 评分, "price": 价格, "strengths": ["优势1", "优势2"]}
  ]
}

要求：使用专业的产品分析语言，包含关键业务指标。

分析iPhone和三星旗舰手机的竞争力，提供详细的产品对比分析。"""

# Test TC006 prompt  
tc006_prompt = """你是一名资深市场分析师。基于提供的市场研究数据，生成JSON格式的行业分析报告：
{
  "status": "comprehensive" or "partial",
  "market_analysis": "智能手机市场趋势分析",
  "key_insights": ["洞察1", "洞察2"],
  "recommendations": ["建议1", "建议2"],
  "confidence_level": "high/medium/low"
}

要求：基于数据提供深度分析，包含具体数据和趋势预测，使用专业市场分析语言。

分析2024年智能手机市场趋势，提供基于数据的行业洞察和战略建议。"""

client = MockLLMClient()

print("=== TC001 Response ===")
tc001_response = client.generate_json_response(tc001_prompt)
print(f"summary_markdown: {tc001_response.get('summary_markdown', 'MISSING')}")
print(f"Contains iPhone: {'iPhone' in tc001_response.get('summary_markdown', '')}")
print(f"Contains 三星: {'三星' in tc001_response.get('summary_markdown', '')}")
print()

print("=== TC006 Response ===")
tc006_response = client.generate_json_response(tc006_prompt)
print(f"market_analysis: {tc006_response.get('market_analysis', 'MISSING')}")
print(f"Contains 智能手机: {'智能手机' in tc006_response.get('market_analysis', '')}")
print(f"Contains AI: {'AI' in tc006_response.get('market_analysis', '')}")
print()

print("Full TC001 response:")
import json
print(json.dumps(tc001_response, ensure_ascii=False, indent=2))
print()

print("Full TC006 response:")
print(json.dumps(tc006_response, ensure_ascii=False, indent=2))
