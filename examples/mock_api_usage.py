#!/usr/bin/env python3
"""
Mock API 使用示例
演示如何集成和使用 Mock RESTful API
"""

import json
import time
from typing import Dict, List, Any

# 添加项目根目录到 Python 路径
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.integration.database_client import create_database_client
from src.integration.batch_test_runner import BatchTestRunner


def demo_basic_usage():
    """演示基本用法"""
    print("🚀 Mock API 基本使用演示")
    print("=" * 50)
    
    # 配置 Mock 模式
    config = {
        'mock_mode': True,
        'mock_api': {
            'client': {
                'base_url': 'http://localhost:8000',
                'timeout': 10
            }
        }
    }
    
    # 创建客户端
    client = create_database_client(config)
    
    # 健康检查
    if client.health_check():
        print("✅ Mock API 服务正常")
    else:
        print("❌ Mock API 服务异常")
        return
    
    # 获取所有测试用例
    print("\n📦 获取所有测试用例:")
    all_cases = client.get_test_cases(batch_size=20)
    print(f"   总共获取到 {len(all_cases)} 个测试用例")
    
    # 按分类筛选
    print("\n🏦 获取金融分类测试用例:")
    finance_cases = client.get_test_cases(
        query_params={'category': 'finance', 'status': 'active'},
        batch_size=10
    )
    print(f"   获取到 {len(finance_cases)} 个金融测试用例")
    for case in finance_cases[:3]:  # 显示前3个
        print(f"   - {case['case_id']}: {case['title']} (分数: {case['relevance_score']})")
    
    # 按ID获取单个用例
    print("\n🔍 按ID获取测试用例:")
    single_case = client.get_test_case_by_id("TC001")
    if single_case:
        print(f"   ✅ 找到用例: {single_case['title']}")
        print(f"      内容长度: {len(single_case['content_text'])} 字符")
        print(f"      标签: {', '.join(single_case['tags'])}")
        print(f"      有效期: {single_case['valid_from']} 至 {single_case['valid_to']}")
    else:
        print("   ❌ 未找到指定用例")


def demo_batch_processing():
    """演示批量处理"""
    print("\n\n🔄 Mock API 批量处理演示")
    print("=" * 50)
    
    # 批量测试配置
    batch_config = {
        'mock_mode': True,
        'batch_size': 15,
        'max_workers': 4,
        'query_params': {
            'status': 'active',
            'min_score': 0.7
        }
    }
    
    # 运行批量测试
    runner = BatchTestRunner(batch_config)
    
    start_time = time.time()
    results = runner.run_complete_pipeline()
    end_time = time.time()
    
    print(f"✅ 批量处理完成")
    print(f"   耗时: {end_time - start_time:.2f} 秒")
    print(f"   数据文件: {results.get('data_file', 'N/A')}")
    print(f"   报告文件: {results.get('report_file', 'N/A')}")


def demo_advanced_queries():
    """演示高级查询"""
    print("\n\n🎯 Mock API 高级查询演示")
    print("=" * 50)
    
    config = {'mock_mode': True}
    client = create_database_client(config)
    
    # 不同分类的查询
    categories = ['finance', 'medical', 'ecommerce', 'education', 'technology']
    
    for category in categories:
        cases = client.get_test_cases(
            query_params={
                'category': category,
                'status': 'active',
                'min_score': 0.75
            },
            batch_size=5
        )
        print(f"   {category.upper():>12}: {len(cases):2d} 个高质量用例")
    
    # 标签查询
    print("\n🏷️  按标签查询:")
    tags_to_query = ['banking', 'guideline', 'customer_service', 'cloud_computing']
    
    for tag in tags_to_query:
        cases = client.get_test_cases(
            query_params={'tag': tag},
            batch_size=3
        )
        if cases:
            print(f"   {tag:>18}: {len(cases)} 个用例")
            for case in cases:
                print(f"        - {case['case_id']}: {case['title'][:30]}...")
        else:
            print(f"   {tag:>18}: 无相关用例")


def demo_error_handling():
    """演示错误处理"""
    print("\n\n⚠️  Mock API 错误处理演示")
    print("=" * 50)
    
    config = {'mock_mode': True}
    client = create_database_client(config)
    
    # 查询不存在的用例
    print("🔍 查询不存在的用例:")
    non_existent = client.get_test_case_by_id("NON_EXISTENT_001")
    if non_existent is None:
        print("   ✅ 正确处理：返回 None")
    else:
        print("   ❌ 错误：应返回 None")
    
    # 查询不存在的分类
    print("\n🔍 查询不存在的分类:")
    invalid_cases = client.get_test_cases(
        query_params={'category': 'invalid_category'},
        batch_size=5
    )
    print(f"   获取到 {len(invalid_cases)} 个无效分类的用例")


def main():
    """主函数"""
    print("🤖 Prompt Assay Mock API 集成演示")
    print("=" * 60)
    
    try:
        demo_basic_usage()
        demo_batch_processing()
        demo_advanced_queries()
        demo_error_handling()
        
        print("\n" + "=" * 60)
        print("🎉 所有演示完成！")
        print("\n📚 下一步:")
        print("   1. 启动 Mock 服务器: python src/integration/mock_api_server.py")
        print("   2. 访问 API 文档: http://localhost:8000/docs")
        print("   3. 运行完整测试: python scripts/run_metadata_tests.py --all")
        
    except Exception as e:
        print(f"\n❌ 演示失败: {e}")
        print("\n💡 请确保:")
        print("   1. Mock 服务器正在运行")
        print("   2. 项目依赖已安装")
        print("   3. 配置文件正确")


if __name__ == "__main__":
    main()