#!/usr/bin/env python3
"""
简单的 BigModel LLM 测试脚本
"""
import os
import sys

def check_api_key():
    """检查API密钥格式"""
    api_key = os.getenv("BIGMODEL_API_KEY")
    
    if not api_key:
        print("❌ 请设置 BIGMODEL_API_KEY 环境变量")
        print("   例如: export BIGMODEL_API_KEY=your_api_key_here")
        return False
    
    print(f"✅ API密钥已设置: {api_key[:10]}...{api_key[-4:] if len(api_key) > 14 else ''}")
    
    # 检查API密钥是否包含非ASCII字符
    try:
        api_key.encode('ascii')
        print("✅ API密钥格式正确 (仅包含ASCII字符)")
    except UnicodeEncodeError:
        print("❌ API密钥包含非ASCII字符，这可能导致编码问题")
        return False
        
    return True

def test_connection():
    """测试基本的API连接"""
    import requests
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    base_url = "https://open.bigmodel.cn/api/coding/paas/v4"
    
    print("\n🧪 测试API连接...")
    
    try:
        # 简单的健康检查请求
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        # 尝试获取模型列表或进行简单的ping测试
        response = requests.get(f"{base_url}/models", headers=headers, timeout=10)
        
        if response.status_code == 200:
            print("✅ API连接成功")
            return True
        else:
            print(f"❌ API连接失败，状态码: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络连接错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 其他错误: {e}")
        return False

if __name__ == "__main__":
    print("🔍 BigModel LLM 连接测试")
    print("=" * 50)
    
    # 检查API密钥
    if not check_api_key():
        sys.exit(1)
    
    # 测试连接
    if test_connection():
        print("\n🎉 BigModel API 基本连接测试成功！")
        print("\n接下来您可以:")
        print("1. 运行完整测试: python test_bigmodel_integration.py")
        print("2. 运行测试用例: export TEST_LLM_TARGET=bigmodel:glm-4.6 && pytest tests/")
        sys.exit(0)
    else:
        print("\n💥 BigModel API 连接测试失败")
        sys.exit(1)