#!/usr/bin/env python3
"""
检查不同的认证方法
"""
import os
import requests

def test_auth_methods():
    """测试不同的认证方法"""
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    base_url = "https://open.bigmodel.cn/api/coding/paas/v4"
    
    print("🔍 测试不同的认证方法")
    print("=" * 50)
    
    # 测试不同的认证头格式
    auth_methods = [
        {
            "name": "Bearer Token",
            "headers": {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
        },
        {
            "name": "API Key直接",
            "headers": {
                "Content-Type": "application/json",
                "Authorization": api_key
            }
        },
        {
            "name": "X-API-Key",
            "headers": {
                "Content-Type": "application/json",
                "X-API-Key": api_key
            }
        }
    ]
    
    payload = {
        "model": "glm-4",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 0.1
    }
    
    for method in auth_methods:
        print(f"\n🧪 测试方法: {method['name']}")
        
        try:
            response = requests.post(
                f"{base_url}/chat/completions",
                headers=method["headers"],
                json=payload,
                timeout=15
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ 认证成功!")
                print(f"响应: {response.text[:200]}...")
                return method["headers"]
            else:
                print(f"响应: {response.text}")
                
        except Exception as e:
            print(f"❌ 请求失败: {e}")
    
    return None

def check_different_endpoints():
    """检查不同的API端点"""
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    
    endpoints = [
        "https://open.bigmodel.cn/api/coding/paas/v4",
        "https://open.bigmodel.cn/api/paas/v4",
        "https://open.bigmodel.cn/api/anthropic"
    ]
    
    print(f"\n🔍 检查不同的API端点")
    print("=" * 50)
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    payload = {
        "model": "glm-4",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 0.1
    }
    
    for endpoint in endpoints:
        print(f"\n🧪 测试端点: {endpoint}")
        
        try:
            response = requests.post(
                f"{endpoint}/chat/completions",
                headers=headers,
                json=payload,
                timeout=15
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code != 401:  # 如果不是未授权错误
                print(f"响应: {response.text}")
            
        except Exception as e:
            print(f"❌ 请求失败: {e}")

if __name__ == "__main__":
    print("检查 BigModel API 认证配置")
    
    # 测试不同的认证方法
    working_method = test_auth_methods()
    
    if working_method:
        print(f"\n🎉 找到有效的认证方法: {working_method}")
    else:
        print(f"\n❌ 所有认证方法都失败了")
        
    # 检查不同的端点
    check_different_endpoints()