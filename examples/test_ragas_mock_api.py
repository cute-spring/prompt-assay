#!/usr/bin/env python3
"""
测试RAGAS测试用例通过Mock API返回
"""

import json
import requests
from typing import List, Dict, Any

def test_ragas_mock_api():
    """测试Mock API的RAGAS功能"""
    base_url = "http://localhost:8000"
    
    print("🚀 测试RAGAS测试用例Mock API")
    print("=" * 60)
    
    try:
        # 测试健康检查
        print("1. 测试健康检查...")
        health_response = requests.get(f"{base_url}/health", timeout=10)
        health_response.raise_for_status()
        print("   ✅ 健康检查正常")
        
        # 测试获取所有RAGAS用例
        print("2. 获取所有RAGAS测试用例...")
        ragas_cases = requests.get(
            f"{base_url}/test-cases",
            params={"tag": "ragas", "limit": 50}
        ).json()
        
        print(f"   ✅ 获取到 {len(ragas_cases['results'])} 个RAGAS测试用例")
        
        # 测试按分类获取
        print("3. 按分类获取RAGAS用例...")
        ragas_by_category = requests.get(
            f"{base_url}/test-cases",
            params={"category": "ragas", "limit": 20}
        ).json()
        
        print(f"   ✅ 按分类获取到 {len(ragas_by_category['results'])} 个用例")
        
        # 测试获取单个RAGAS用例
        print("4. 获取单个RAGAS用例...")
        if ragas_cases['results']:
            first_case_id = ragas_cases['results'][0]['case_id']
            single_case = requests.get(f"{base_url}/test-cases/{first_case_id}").json()
            
            print(f"   ✅ 获取到用例: {single_case['case_id']}")
            print(f"      标题: {single_case['title']}")
            print(f"      标签: {single_case['tags']}")
            
            # 检查metadata字段
            if 'metadata' in single_case:
                print(f"      模型: {single_case['metadata'].get('target_model', 'N/A')}")
                print(f"      指标: {[c['metric'] for c in single_case['metadata'].get('evaluation_criteria', []) if 'metric' in c]}")
        
        # 测试过滤功能
        print("5. 测试过滤功能...")
        
        # 按指标过滤
        faithfulness_cases = requests.get(
            f"{base_url}/test-cases",
            params={"tag": "metric_faithfulness", "limit": 10}
        ).json()
        
        print(f"   ✅ Faithfulness指标用例: {len(faithfulness_cases['results'])} 个")
        
        # 按测试类型过滤
        positive_cases = requests.get(
            f"{base_url}/test-cases",
            params={"tag": "positive", "limit": 10}
        ).json()
        
        negative_cases = requests.get(
            f"{base_url}/test-cases",
            params={"tag": "negative", "limit": 10}
        ).json()
        
        print(f"   ✅ 正面用例: {len(positive_cases['results'])} 个")
        print(f"   ✅ 负面用例: {len(negative_cases['results'])} 个")
        
        # 测试统计信息
        print("6. 获取统计信息...")
        stats = requests.get(f"{base_url}/stats").json()
        
        total_cases = stats['total_cases']
        ragas_count = len(ragas_cases['results'])
        
        print(f"   ✅ 总用例数: {total_cases}")
        print(f"   ✅ RAGAS用例数: {ragas_count}")
        print(f"   ✅ RAGAS占比: {ragas_count/total_cases*100:.1f}%")
        
        # 显示一些示例用例
        print("\n📋 RAGAS测试用例示例:")
        print("-" * 50)
        
        for i, case in enumerate(ragas_cases['results'][:3]):
            print(f"{i+1}. {case['case_id']}: {case['title']}")
            print(f"   标签: {case['tags']}")
            print(f"   分数: {case['relevance_score']}")
            
            if 'metadata' in case:
                metadata = case['metadata']
                if 'user_input' in metadata:
                    print(f"   用户输入: {metadata['user_input'][:50]}...")
                if 'evaluation_criteria' in metadata:
                    metrics = [c['metric'] for c in metadata['evaluation_criteria'] if 'metric' in c]
                    if metrics:
                        print(f"   评估指标: {metrics}")
            print()
        
        print("🎉 所有测试通过！")
        print("\n📊 总结:")
        print(f"   - 总RAGAS用例: {ragas_count}")
        print(f"   - Faithfulness指标: {len(faithfulness_cases['results'])} 个")
        print(f"   - 正面测试用例: {len(positive_cases['results'])} 个")
        print(f"   - 负面测试用例: {len(negative_cases['results'])} 个")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_ragas_metadata():
    """测试RAGAS用例的元数据完整性"""
    print("\n🔍 测试RAGAS元数据完整性...")
    
    try:
        # 获取所有RAGAS用例
        response = requests.get(
            "http://localhost:8000/test-cases",
            params={"tag": "ragas", "limit": 50}
        )
        response.raise_for_status()
        
        cases = response.json()['results']
        
        required_metadata_fields = [
            'target_model', 'judge_model', 'user_input', 
            'system_prompt', 'evaluation_criteria'
        ]
        
        complete_cases = 0
        
        for case in cases:
            if 'metadata' in case:
                metadata = case['metadata']
                # 检查必需字段
                has_all_required = all(field in metadata for field in required_metadata_fields)
                if has_all_required:
                    complete_cases += 1
        
        completeness = complete_cases / len(cases) * 100 if cases else 0
        
        print(f"   ✅ 元数据完整度: {completeness:.1f}% ({complete_cases}/{len(cases)})")
        print(f"   ✅ 必需字段: {required_metadata_fields}")
        
        return completeness > 80  # 至少80%的用例有完整元数据
        
    except Exception as e:
        print(f"❌ 元数据测试失败: {e}")
        return False

def main():
    """主函数"""
    print("🤖 RAGAS Mock API 集成测试")
    print("=" * 60)
    
    # 检查Mock服务器是否运行
    try:
        requests.get("http://localhost:8000/health", timeout=5)
        print("✅ Mock API服务器正在运行")
    except:
        print("❌ Mock API服务器未运行")
        print("💡 请先启动服务器: python src/integration/mock_api_server.py")
        return
    
    # 运行测试
    success = test_ragas_mock_api()
    metadata_success = test_ragas_metadata()
    
    print("\n" + "=" * 60)
    if success and metadata_success:
        print("🎉 所有测试通过！RAGAS测试用例已成功通过Mock API返回")
        print("\n🚀 下一步:")
        print("   1. 访问API文档: http://localhost:8000/docs")
        print("   2. 查看所有RAGAS用例: http://localhost:8000/test-cases?tag=ragas")
        print("   3. 使用批量测试功能进行集成测试")
    else:
        print("❌ 部分测试失败")
        
    return success and metadata_success

if __name__ == "__main__":
    main()