#!/usr/bin/env python3
"""
检查 API 密钥内容
"""
import os

def analyze_api_key():
    """分析 API 密钥内容"""
    
    api_key = os.getenv("BIGMODEL_API_KEY")
    
    if not api_key:
        print("❌ BIGMODEL_API_KEY 环境变量未设置")
        return
    
    print(f"🔍 API 密钥分析")
    print("=" * 50)
    print(f"密钥长度: {len(api_key)} 字符")
    print(f"密钥内容: {repr(api_key)}")
    
    # 检查每个字符
    print("\n📊 字符分析:")
    for i, char in enumerate(api_key):
        try:
            char.encode('ascii')
            print(f"  {i:2d}: '{char}' (ASCII)")
        except UnicodeEncodeError:
            print(f"  {i:2d}: '{char}' (非ASCII - Unicode: {ord(char)})")
    
    # 检查编码问题
    print("\n🔧 编码测试:")
    encodings = ['ascii', 'utf-8', 'latin-1']
    
    for encoding in encodings:
        try:
            encoded = api_key.encode(encoding)
            print(f"✅ {encoding}: 可编码 ({len(encoded)} 字节)")
        except UnicodeEncodeError as e:
            print(f"❌ {encoding}: 编码失败 - {e}")
    
    # 建议
    print(f"\n💡 建议:")
    print("1. 请确保 API 密钥只包含 ASCII 字符 (字母、数字、下划线等)")
    print("2. 智谱AI的 API 密钥通常以 'zhipu_' 开头")
    print("3. 如果包含中文字符，请重新获取正确的 API 密钥")
    
    # 显示前几个字符
    if len(api_key) > 10:
        print(f"4. 当前密钥开头: {api_key[:10]}...")
    else:
        print(f"4. 当前密钥: {api_key}")

if __name__ == "__main__":
    analyze_api_key()