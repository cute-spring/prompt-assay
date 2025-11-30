#!/usr/bin/env python3
"""
简单的 BigModel API 连接测试
"""
import os
import json
import requests

def test_basic_connection():
    """测试基本的API连接"""
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    if not api_key:
        print("❌ BIGMODEL_API_KEY 环境变量未设置")
        return False
    
    base_url = "https://open.bigmodel.cn/api/paas/v4"
    
    print("🧪 测试 BigModel API 基本连接")
    print("=" * 50)
    print(f"API Key: {api_key[:10]}...{api_key[-4:]}")
    print(f"Base URL: {base_url}")
    
    # 尝试一个更简单的请求
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    # 使用更保守的参数
    payload = {
        "model": "glm-4-flash",  # 使用更轻量的模型
        "messages": [
            {
                "role": "user",
                "content": "你好，请回复'测试成功'"
            }
        ],
        "temperature": 0.7,
        "max_tokens": 100,
        "stream": False
    }
    
    print(f"\n📤 请求端点: {base_url}/chat/completions")
    
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"📥 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API 连接成功!")
            print(f"📝 响应内容: {result}")
            return True
        else:
            print(f"❌ API 请求失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
            # 尝试解析错误详情
            try:
                error_data = response.json()
                print(f"错误详情: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
            except:
                pass
                
            return False
            
    except requests.exceptions.Timeout:
        print("❌ 请求超时 - 请检查网络连接")
        return False
        
    except requests.exceptions.ConnectionError:
        print("❌ 连接错误 - 请检查网络连接")
        return False
        
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        return False

if __name__ == "__main__":
    success = test_basic_connection()
    
    if success:
        print("\n🎉 基本连接测试成功!")
    else:
        print("\n💥 连接测试失败")
        print("\n📋 建议:")
        print("1. 确认 BIGMODEL_API_KEY 环境变量已设置")
        print("2. 确认 API 密钥有效且余额充足")
        print("3. 检查网络连接")