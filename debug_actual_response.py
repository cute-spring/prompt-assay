#!/usr/bin/env python3

import sys
import os

# Add the src directory to the path
sys.path.insert(0, '/Users/gavinzhang/prompt-assay/src')

# Import the MockLLMClient directly without circular imports
import importlib.util
spec = importlib.util.spec_from_file_location("utils", "/Users/gavinzhang/prompt-assay/src/framework/utils.py")
utils = importlib.util.module_from_spec(spec)

# Execute the module to avoid circular imports
with open("/Users/gavinzhang/prompt-assay/src/framework/utils.py", "r", encoding="utf-8") as f:
    code = f.read()
    # Remove problematic imports
    code = code.replace("import logging", "# import logging")
    code = code.replace("from . import", "# from . import")
    exec(code, utils.__dict__)

# Create MockLLMClient instance
client = utils.MockLLMClient()

# TC006 prompt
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

print("=== Testing TC006 Prompt ===")
print(f"Prompt length: {len(tc006_prompt)}")
print(f"Contains '智能手机': {'智能手机' in tc006_prompt}")
print(f"Contains '市场': {'市场' in tc006_prompt}")

# Get the response
response = client.generate_json_response(tc006_prompt)

print(f"\n=== Response ===")
print(f"Status: {response.get('status', 'MISSING')}")
print(f"Has market_analysis: {'market_analysis' in response}")
print(f"market_analysis content: '{response.get('market_analysis', 'MISSING')}'")

# Check if the required keywords are present
if 'market_analysis' in response:
    market_text = response['market_analysis']
    expected_keywords = ["智能手机", "消费者", "AI", "市场", "增长"]
    missing = [k for k in expected_keywords if k not in market_text]
    print(f"\n=== Keyword Analysis ===")
    print(f"Missing keywords: {missing}")
    print(f"All keywords found: {len(missing) == 0}")
else:
    print(f"\n=== Response Keys ===")
    print(f"Available keys: {list(response.keys())}")