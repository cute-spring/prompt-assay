#!/usr/bin/env python3
"""
Real API 集成演示
演示如何通过配置切换到真实的 API 服务（此处使用 Mock Server 模拟真实环境）
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.integration.database_client import create_database_client

def main():
    print("🌍 真实 API 集成模式演示")
    print("=" * 50)
    print("说明: 本示例演示如何通过修改配置，将 Mock 模式切换为真实 API 调用模式。")
    print("      为了演示方便，我们这里连接的仍然是本地运行的 API Server，")
    print("      但在客户端看来，这就是一个外部的真实 API。")
    print("-" * 50)

    # 1. 配置：关闭 mock_mode，提供 database_api 配置
    # 在实际生产环境中，这些通常来自环境变量或 secrets 管理器
    config = {
        'mock_mode': False,  # <--- 关键点：关闭 Mock 模式
        'database_api': {
            'base_url': 'http://localhost:8000',  # 真实 API 的地址
            'api_key': 'your-production-api-key', # 真实 API 的鉴权密钥
            'timeout': 10
        }
    }

    print("\n📝 配置详情:")
    print(f"   Mock Mode: {config['mock_mode']}")
    print(f"   Base URL:  {config['database_api']['base_url']}")
    print("-" * 50)

    try:
        # 2. 创建客户端
        print("\n🔌 正在连接 API...")
        client = create_database_client(config)

        # 3. 验证连接 (Health Check)
        if client.health_check():
            print("✅ 连接成功! API 服务状态正常")
        else:
            print("❌ 连接失败: 无法连接到 API 服务器")
            return

        # 4. 获取数据
        print("\n📦 正在获取测试用例...")
        cases = client.get_test_cases(batch_size=5)
        
        print(f"✅ 成功获取 {len(cases)} 个测试用例:")
        for case in cases:
            print(f"   - [{case['case_id']}] {case['title']}")

        # 5. 获取单个用例
        if cases:
            first_id = cases[0]['case_id']
            print(f"\n🔍 获取单个详情 ({first_id})...")
            detail = client.get_test_case_by_id(first_id)
            if detail:
                print(f"   标题: {detail.get('title')}")
                print(f"   分类: {detail.get('category')}")
                print("   ✅ 获取详情成功")

    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
