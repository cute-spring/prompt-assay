#!/usr/bin/env python3
"""
使用示例参数测试 BigModel API
"""
import os
import json
import requests

def test_with_example_parameters():
    """使用示例参数测试 BigModel API"""
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    base_url = "https://open.bigmodel.cn/api/paas/v4"
    
    print("🧪 使用示例参数测试 BigModel API")
    print("=" * 60)
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    # 使用您提供的示例参数
    payload = {
        "model": "glm-4.5-x",
        "messages": [
            {
                "role": "system",
                "content": "你是一个有用的AI助手。"
            },
            {
                "role": "user", 
                "content": "请介绍一下人工智能的发展历程。"
            }
        ],
        "temperature": 1,
        "max_tokens": 65536,
        "stream": False
    }
    
    print(f"📤 请求端点: {base_url}/chat/completions")
    print(f"📋 请求参数:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        print(f"\n📥 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ API 请求成功!")
            result = response.json()
            print(f"📝 响应内容:")
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return True
        else:
            print(f"❌ API 请求失败")
            print(f"错误信息: {response.text}")
            
            # 尝试解析错误详情
            try:
                error_data = response.json()
                print(f"错误详情: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
            except:
                pass
                
            return False
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_bigmodel_client_integration():
    """测试 BigModelClient 集成"""
    
    print(f"\n🔧 测试 BigModelClient 集成")
    print("=" * 60)
    
    try:
        from src.framework.utils import BigModelClient
        
        # 测试客户端初始化
        client = BigModelClient(model="glm-4.5-x")
        print("✅ BigModelClient 初始化成功")
        
        # 测试生成响应
        test_prompt = "请用JSON格式回复，包含{'status': 'success', 'message': '测试成功'}"
        
        print("📤 发送测试请求...")
        response = client.generate_json_response(test_prompt)
        
        print("✅ BigModelClient 请求成功")
        print(f"📝 响应: {response}")
        return True
        
    except Exception as e:
        print(f"❌ BigModelClient 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("测试 BigModel API 集成")
    
    # 测试直接API调用
    api_success = test_with_example_parameters()
    
    # 测试客户端集成
    client_success = test_bigmodel_client_integration()
    
    if api_success and client_success:
        print("\n🎉 BigModel API 集成测试完全成功!")
    else:
        print("\n💥 集成测试失败")
        print("\n📋 建议:")
        print("1. 确认 API 密钥有效且余额充足")
        print("2. 检查网络连接")
        print("3. 确认端点 URL 正确")