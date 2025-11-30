#!/usr/bin/env python3

# Simple debug to check TC006 prompt matching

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

print("=== TC006 Prompt Analysis ===")
print(f"Contains '智能手机': {'智能手机' in tc006_prompt}")
print(f"Contains '市场': {'市场' in tc006_prompt}")
print(f"Contains 'AI': {'AI' in tc006_prompt}")
print(f"Contains '增长': {'增长' in tc006_prompt}")

# Check what the expected response should contain
print("\n=== Expected Keywords ===")
expected_keywords = ["智能手机", "消费者", "AI", "市场", "增长"]
print(f"Keywords to find: {expected_keywords}")

# Simulate what the MockLLMClient should return
mock_response = {
    "status": "comprehensive",
    "market_analysis": "2024年智能手机市场主要受AI功能、折叠屏技术和可持续性设计驱动。消费者最关注相机质量和电池续航，市场竞争加剧，新兴技术如生成式AI和5G-Advanced正在重塑行业格局。智能手机市场持续增长，AI功能成为主要差异化因素，消费者需求多样化推动市场扩张。",
    "key_insights": ["AI功能驱动市场增长", "折叠屏技术普及", "可持续设计重要性提升", "消费者需求多样化", "市场竞争格局变化"],
    "recommendations": ["投资AI研发", "优化相机系统", "加强电池技术", "关注消费者偏好", "拓展新兴市场"],
    "confidence_level": "high"
}

print(f"\n=== Mock Response market_analysis ===")
print(mock_response["market_analysis"])

print(f"\n=== Keyword Check ===")
market_analysis = mock_response["market_analysis"]
missing = [k for k in expected_keywords if k not in market_analysis]
print(f"Missing keywords: {missing}")
print(f"All keywords found: {len(missing) == 0}")