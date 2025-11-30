#!/usr/bin/env python3
"""
BigModel API 调试脚本
"""
import os
import json
import requests

def debug_bigmodel_api():
    """调试 BigModel API 请求"""
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    base_url = "https://open.bigmodel.cn/api/coding/paas/v4"
    
    print("🔍 调试 BigModel API 请求")
    print("=" * 50)
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    # 测试不同的请求体
    test_payloads = [
        {
            "model": "glm-4",
            "messages": [
                {"role": "system", "content": "你是一个有用的助手。"},
                {"role": "user", "content": "请回复'Hello World'"}
            ],
            "temperature": 0.1,
            "max_tokens": 100
        },
        {
            "model": "glm-4",
            "messages": [
                {"role": "user", "content": "请回复'Hello World'"}
            ],
            "temperature": 0.1
        }
    ]
    
    for i, payload in enumerate(test_payloads, 1):
        print(f"\n🧪 测试请求 #{i}")
        print(f"请求体: {json.dumps(payload, ensure_ascii=False)}")
        
        try:
            response = requests.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            print(f"状态码: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            
            if response.status_code == 200:
                print("✅ 请求成功!")
                print(f"响应: {response.text}")
                break
            else:
                print(f"❌ 请求失败")
                print(f"错误信息: {response.text}")
                
                # 如果是 400 错误，尝试获取更多详细信息
                if response.status_code == 400:
                    try:
                        error_data = response.json()
                        print(f"错误详情: {error_data}")
                    except:
                        pass
                        
        except Exception as e:
            print(f"❌ 请求异常: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    debug_bigmodel_api()