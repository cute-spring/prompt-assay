#!/usr/bin/env python3
"""
元数据测试运行脚本
运行所有元数据相关的测试用例
"""

import os
import sys
import json
import subprocess
import argparse
from pathlib import Path

# 添加项目根目录到Python路径
project_root = str(Path(__file__).parent.parent)
sys.path.insert(0, project_root)

from src.utils.metadata_filter import filter_chunks_by_metadata


def run_pytest_tests():
    """运行pytest单元测试"""
    print("🚀 运行元数据验证单元测试...")
    
    test_path = os.path.join(project_root, 'tests', 'test_metadata_validation.py')
    
    result = subprocess.run([
        sys.executable, '-m', 'pytest', 
        test_path, '-v', '--tb=short'
    ], capture_output=True, text=True)
    
    print(result.stdout)
    if result.stderr:
        print("❌ 测试错误:", result.stderr)
    
    return result.returncode == 0


def load_test_data():
    """加载测试数据"""
    test_data_path = os.path.join(project_root, 'test_data', 'metadata_enriched_chunks.json')
    
    try:
        with open(test_data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✅ 成功加载 {len(data['chunks'])} 个测试chunks")
        return data['chunks']
    except Exception as e:
        print(f"❌ 加载测试数据失败: {e}")
        return None


def demonstrate_metadata_filtering(chunks):
    """演示元数据过滤功能"""
    print("\n🎯 演示元数据过滤功能...")
    
    # 测试1: 金融信息过滤
    print("\n1. 金融信息过滤 (当前有效利率)")
    financial_chunks = filter_chunks_by_metadata(
        chunks=chunks,
        required_tags=["banking", "deposit", "current"],
        validate_from_date="<= current_date",
        validate_to_date=">= current_date",
        current_date="2024-08-15"
    )
    print(f"   找到 {len(financial_chunks)} 个相关结果")
    for chunk in financial_chunks:
        print(f"   - {chunk['id']}: {chunk['metadata']['title']}")
    
    # 测试2: 排除过期信息
    print("\n2. 排除过期信息")
    current_chunks = filter_chunks_by_metadata(
        chunks=chunks,
        excluded_tags=["deprecated"],
        validate_to_date=">= current_date",
        current_date="2024-08-15"
    )
    print(f"   当前有效信息: {len(current_chunks)} 个")
    
    # 测试3: 医疗指南过滤
    print("\n3. 医疗指南过滤")
    medical_chunks = filter_chunks_by_metadata(
        chunks=chunks,
        required_tags=["healthcare", "treatment"],
        current_date="2024-08-15"
    )
    print(f"   找到 {len(medical_chunks)} 个医疗相关结果")
    for chunk in medical_chunks:
        print(f"   - {chunk['id']}: {chunk['metadata']['title']}")


def run_specific_test_case(test_case_path):
    """运行特定的测试用例文件"""
    print(f"\n📋 运行测试用例: {os.path.basename(test_case_path)}")
    
    # 这里可以集成到您的测试运行框架
    # 目前先显示测试用例内容
    try:
        with open(test_case_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 简单的测试用例解析（实际应该使用YAML解析器）
        if 'test_id:' in content:
            test_id = content.split('test_id:')[1].split('\n')[0].strip()
            description = content.split('description:')[1].split('\n')[0].strip() if 'description:' in content else ""
            print(f"   Test ID: {test_id}")
            print(f"   描述: {description}")
            print("   ✅ 测试用例格式正确")
            return True
        else:
            print("   ❌ 无效的测试用例格式")
            return False
            
    except Exception as e:
        print(f"   ❌ 读取测试用例失败: {e}")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='运行元数据测试套件')
    parser.add_argument('--test-case', help='运行特定的测试用例文件')
    parser.add_argument('--demo', action='store_true', help='演示元数据过滤功能')
    parser.add_argument('--all', action='store_true', help='运行所有测试')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🤖 元数据测试套件")
    print("=" * 60)
    
    success = True
    
    if args.test_case:
        # 运行特定测试用例
        success = run_specific_test_case(args.test_case)
    
    elif args.demo:
        # 演示功能
        chunks = load_test_data()
        if chunks:
            demonstrate_metadata_filtering(chunks)
    
    elif args.all:
        # 运行所有测试
        print("🔧 运行完整的元数据测试套件...")
        
        # 1. 运行单元测试
        success = run_pytest_tests()
        
        # 2. 演示功能
        chunks = load_test_data()
        if chunks:
            demonstrate_metadata_filtering(chunks)
        
        # 3. 运行所有测试用例
        test_cases_dir = os.path.join(project_root, 'test_cases', 'metadata')
        if os.path.exists(test_cases_dir):
            print(f"\n📁 运行目录中的测试用例: {test_cases_dir}")
            for test_file in os.listdir(test_cases_dir):
                if test_file.endswith('.yaml') or test_file.endswith('.yml'):
                    test_case_path = os.path.join(test_cases_dir, test_file)
                    run_specific_test_case(test_case_path)
    
    else:
        print("请指定运行选项:")
        print("  --demo         演示元数据过滤功能")
        print("  --all          运行所有测试")
        print("  --test-case    运行特定测试用例")
        return
    
    print("\n" + "=" * 60)
    if success:
        print("✅ 测试完成!")
    else:
        print("❌ 测试失败!")
    print("=" * 60)


if __name__ == "__main__":
    main()