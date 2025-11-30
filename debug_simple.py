#!/usr/bin/env python3

# Simple debug to check what prompts trigger which responses

# Test prompts
tc001_prompt = "分析iPhone和三星旗舰手机的竞争力，提供详细的产品对比分析。"
tc006_prompt = "分析2024年智能手机市场趋势，提供基于数据的行业洞察和战略建议。"

print("=== Prompt Analysis ===")
print(f"TC001 prompt: {tc001_prompt}")
print(f"TC006 prompt: {tc006_prompt}")

print("\n=== TC001 prompt analysis ===")
print(f"Contains 'product': {'product' in tc001_prompt.lower()}")
print(f"Contains 'analyze': {'analyze' in tc001_prompt.lower()}")
print(f"Contains 'summary': {'summary' in tc001_prompt.lower()}")
print(f"Contains 'iPhone': {'iPhone' in tc001_prompt}")
print(f"Contains '三星': {'三星' in tc001_prompt}")
print(f"Contains '手机': {'手机' in tc001_prompt}")

print("\n=== TC006 prompt analysis ===")
print(f"Contains 'product': {'product' in tc006_prompt.lower()}")
print(f"Contains 'analyze': {'analyze' in tc006_prompt.lower()}")
print(f"Contains 'summary': {'summary' in tc006_prompt.lower()}")
print(f"Contains '智能手机': {'智能手机' in tc006_prompt}")
print(f"Contains '市场': {'市场' in tc006_prompt}")
print(f"Contains 'AI': {'AI' in tc006_prompt}")
print(f"Contains '增长': {'增长' in tc006_prompt}")