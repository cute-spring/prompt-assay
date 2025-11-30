#!/usr/bin/env python3
"""
BigModel LLM 集成测试脚本
"""
import os
import sys
from src.framework.utils import BigModelClient

def test_bigmodel_client():
    """测试 BigModelClient 基本功能"""
    
    # 检查API密钥
    api_key = os.getenv("BIGMODEL_API_KEY")
    if not api_key:
        print("❌ 请设置 BIGMODEL_API_KEY 环境变量")
        return False
    
    print("🧪 开始测试 BigModelClient...")
    
    try:
        # 创建客户端
        client = BigModelClient(model="glm-4.6")
        print("✅ BigModelClient 初始化成功")
        
        # 测试简单的JSON响应
        test_prompt = """请用JSON格式回复，包含以下字段：
        {
            "status": "success", 
            "message": "测试成功",
            "timestamp": "当前时间"
        }
        """
        
        print("📤 发送测试请求...")
        response = client.generate_json_response(test_prompt)
        
        print("✅ BigModel API 请求成功")
        print("📥 响应内容:")
        print(response)
        
        # 检查响应格式
        if isinstance(response, dict):
            print("✅ 响应格式正确 (JSON字典)")
            return True
        else:
            print("❌ 响应格式不正确")
            return False
            
    except Exception as e:
        print(f"❌ BigModelClient 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_bigmodel_client()
    if success:
        print("\n🎉 BigModel LLM 集成测试成功！")
        sys.exit(0)
    else:
        print("\n💥 BigModel LLM 集成测试失败")
        sys.exit(1)