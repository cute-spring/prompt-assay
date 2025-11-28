"""
Ragas集成使用示例

展示两种集成模式的使用方法：
1. 函数包装器模式 - RagasLightweight类
2. 装饰器模式 - @with_ragas装饰器
"""

import asyncio
import os
from src.extensions.ragas_integration import (
    RagasLightweight,
    with_ragas,
    FAITHFULNESS,
    ANSWER_RELEVANCE,
    evaluate_single,
    evaluate_multiple
)


# 示例1: 函数包装器模式 - 精细控制
async def example_function_wrapper():
    """函数包装器模式使用示例"""
    print("=== 函数包装器模式示例 ===")
    
    # 检查Ragas可用性
    if not RagasLightweight.is_available():
        print("Ragas未安装，跳过示例")
        print("安装命令: pip install ragas")
        return
    
    # 测试数据
    question = "公司2024年第三季度的业绩如何？"
    answer = "公司报告2024年第三季度增长8%，主要得益于亚洲市场的强劲表现。"
    context = "公司报告2024年第三季度增长8%，由亚洲市场的强劲表现推动。该地区的销售对整体增长有显著贡献。"
    
    # 1. 单一指标评估
    print("\n1. 单一指标评估 (事实准确性):")
    faithfulness_score = await RagasLightweight.evaluate_single(
        FAITHFULNESS, question, answer, context
    )
    print(f"   事实准确性得分: {faithfulness_score:.3f}")
    print(f"   是否通过 (阈值0.7): {faithfulness_score >= 0.7}")
    
    # 2. 多指标评估
    print("\n2. 多指标评估:")
    metrics = [FAITHFULNESS, ANSWER_RELEVANCE]
    scores = await RagasLightweight.evaluate_multiple(
        metrics, question, answer, context
    )
    
    for metric, score in scores.items():
        print(f"   {metric}: {score:.3f} ({'通过' if score >= 0.7 else '未通过'})")
    
    # 3. 直接使用导出的函数
    print("\n3. 使用导出的函数:")
    relevance_score = await evaluate_single(ANSWER_RELEVANCE, question, answer)
    print(f"   答案相关性得分: {relevance_score:.3f}")


# 示例2: 装饰器模式 - 无侵入集成
@with_ragas(FAITHFULNESS, threshold=0.75)
async def existing_test_function(user_input: str, response: str, context_data: str):
    """
    原有的测试函数 - 通过装饰器自动获得Ragas增强
    
    这个函数原本只有基础验证逻辑，通过@with_ragas装饰器
    自动添加了事实准确性评估能力。
    """
    print(f"\n=== 执行原有测试函数 ===")
    print(f"用户输入: {user_input}")
    print(f"模型响应: {response}")
    
    # 原有的验证逻辑（保持不变）
    original_result = {
        'answer': response,
        'validated': True,
        'timestamp': '2024-11-27T10:00:00'
    }
    
    return original_result


# 示例3: 多指标装饰器
@with_ragas([FAITHFULNESS, ANSWER_RELEVANCE], threshold=0.7)
async def comprehensive_test_function(user_input, response, context):
    """
    综合测试函数 - 使用多个Ragas指标
    """
    # 原有的复杂验证逻辑
    result = {
        'input': user_input,
        'output': response,
        'context_used': context,
        'basic_validation': 'passed'
    }
    
    return result


async def run_examples():
    """运行所有示例"""
    print("Ragas集成使用示例")
    print("=" * 50)
    
    # 测试数据
    test_data = {
        'user_input': "公司2024年第三季度的业绩如何？",
        'response': "公司报告2024年第三季度增长8%，主要得益于亚洲市场的强劲表现。",
        'context_data': "公司报告2024年第三季度增长8%，由亚洲市场的强劲表现推动。该地区的销售对整体增长有显著贡献。"
    }
    
    # 运行函数包装器示例
    await example_function_wrapper()
    
    # 运行装饰器示例
    print("\n\n=== 装饰器模式示例 ===")
    
    # 示例2: 单指标装饰器
    print("\n1. 单指标装饰器:")
    result1 = await existing_test_function(**test_data)
    print(f"   函数结果: {result1}")
    
    # 示例3: 多指标装饰器
    print("\n2. 多指标装饰器:")
    result2 = await comprehensive_test_function(**test_data)
    print(f"   函数结果: {result2}")
    
    print("\n" + "=" * 50)
    print("示例执行完成！")


if __name__ == "__main__":
    # 可选: 启用调试模式
    RagasLightweight.set_debug(True)
    
    # 运行示例
    asyncio.run(run_examples())