#!/usr/bin/env python3
"""
修复编码问题的测试
"""
import os
import requests

def test_with_fixed_encoding():
    """使用修复的编码方式测试"""
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    base_url = "https://open.bigmodel.cn/api/coding/paas/v4"
    
    print("🔧 测试修复编码问题")
    print("=" * 50)
    
    # 手动构建请求，避免编码问题
    headers = {
        "Content-Type": "application/json"
    }
    
    # 手动设置 Authorization 头，避免字符串格式化问题
    auth_header = "Bearer " + api_key
    headers["Authorization"] = auth_header
    
    print(f"Authorization头: {auth_header[:20]}...")
    
    payload = {
        "model": "glm-4",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 0.1,
        "max_tokens": 100
    }
    
    try:
        print("📤 发送请求...")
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
            return True
        else:
            print(f"❌ 请求失败")
            print(f"错误信息: {response.text}")
            
            # 检查是否是认证问题
            if response.status_code == 401:
                print("🔍 认证失败，可能是:")
                print("  1. API 密钥已过期")
                print("  2. API 密钥格式不正确")
                print("  3. 需要不同的认证方式")
                
            return False
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_if_zhipu_key():
    """检查是否是智谱AI的密钥"""
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    
    print(f"\n🔍 检查API密钥类型")
    print("=" * 50)
    
    # 智谱AI密钥通常以 zhipu_ 开头
    if api_key.startswith("zhipu_"):
        print("✅ 密钥格式: 智谱AI标准格式")
        return True
    elif "." in api_key and len(api_key) > 30:
        print("⚠️  密钥格式: 可能不是智谱AI的标准格式")
        print("   智谱AI密钥通常以 'zhipu_' 开头")
        print("   当前密钥可能来自其他平台或自定义格式")
        return False
    else:
        print("❓ 密钥格式: 无法识别")
        return False

if __name__ == "__main__":
    print("测试 BigModel API 连接")
    
    # 检查密钥类型
    check_if_zhipu_key()
    
    # 测试连接
    success = test_with_fixed_encoding()
    
    if success:
        print("\n🎉 API 连接测试成功!")
    else:
        print("\n💥 API 连接测试失败")
        print("\n📋 下一步建议:")
        print("1. 确认您使用的是智谱AI的正确 API 密钥")
        print("2. 检查密钥是否已过期")
        print("3. 查看智谱AI平台的文档确认正确的端点格式")
        print("4. 确认您的账户有足够的余额或权限")