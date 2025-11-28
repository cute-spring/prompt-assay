# 环境变量管理最佳实践

## 概述
本文档提供LLM测试框架中环境变量管理的最佳实践指南，确保安全、可维护的配置管理。

## 核心原则

### 1. 安全性
- 永远不要将API密钥硬编码在代码中
- 使用环境变量存储敏感信息
- 在版本控制中忽略.env文件

### 2. 可维护性
- 使用一致的命名约定
- 提供清晰的文档说明
- 支持多环境配置

### 3. 可移植性
- 提供示例配置文件
- 支持不同的部署环境
- 易于本地开发和CI/CD集成

## 环境变量清单

### 必需变量
```bash
# OpenAI配置
OPENAI_API_KEY=sk-...

# Azure OpenAI配置  
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Ollama配置（本地开发）
OLLAMA_BASE_URL=http://localhost:11434

# Google Vertex AI配置
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account-key.json
GOOGLE_CLOUD_PROJECT=your-project-id
```

### 可选变量
```bash
# 调试和日志
LLM_TEST_DEBUG=false
LLM_TEST_LOG_LEVEL=INFO

# 超时配置
LLM_TEST_TIMEOUT=30
LLM_TEST_EMBEDDING_TIMEOUT=60

# 重试配置
LLM_TEST_MAX_RETRIES=3
LLM_TEST_RETRY_DELAY=2
```

## 配置文件示例

### .env.example
```bash
# 复制此文件为 .env 并填写实际值

# OpenAI配置
OPENAI_API_KEY=your_openai_api_key_here

# Azure OpenAI配置
AZURE_OPENAI_API_KEY=your_azure_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Ollama配置
OLLAMA_BASE_URL=http://localhost:11434

# 调试配置
LLM_TEST_DEBUG=false
LLM_TEST_LOG_LEVEL=INFO
```

### .gitignore 配置
确保在.gitignore中添加：
```gitignore
# 环境变量文件
.env
.env.local
.env.production

# 服务账户密钥
*.json
*.p12
*.key
```

## 最佳实践

### 1. 本地开发
```bash
# 创建本地环境文件
cp .env.example .env.local

# 编辑本地配置
vim .env.local

# 使用dotenv加载配置
python -m dotenv run pytest
```

### 2. CI/CD集成
```bash
# 在CI系统中配置环境变量
# GitHub Actions示例
env:
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  AZURE_OPENAI_API_KEY: ${{ secrets.AZURE_OPENAI_API_KEY }}
```

### 3. 多环境支持
```python
import os
from dotenv import load_dotenv

def load_environment(env_name="local"):
    """加载指定环境的环境变量"""
    env_file = f".env.{env_name}"
    if os.path.exists(env_file):
        load_dotenv(env_file)
    else:
        # 回退到默认.env文件
        load_dotenv()
```

### 4. 验证配置
```python
def validate_environment():
    """验证必需的环境变量"""
    required_vars = [
        "OPENAI_API_KEY",
        # 根据使用的提供商添加其他必需变量
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing_vars)}"
        )
```

## 安全注意事项

### 1. 密钥轮换
- 定期轮换API密钥
- 使用密钥管理服务（如AWS Secrets Manager、Azure Key Vault）
- 实现自动密钥轮换机制

### 2. 访问控制
- 遵循最小权限原则
- 为不同环境使用不同的API密钥
- 监控API使用情况

### 3. 审计日志
- 记录API调用和配置更改
- 设置异常检测和告警
- 定期审查访问日志

## 故障排除

### 常见问题
1. **环境变量未加载**：确保正确加载dotenv或设置环境变量
2. **权限错误**：检查API密钥权限和配额
3. **网络问题**：验证网络连接和防火墙设置

### 调试技巧
```python
import os

# 检查环境变量是否设置
print("OPENAI_API_KEY set:", bool(os.getenv("OPENAI_API_KEY")))
print("Current environment:", os.environ.get("ENVIRONMENT", "development"))
```

## 相关资源
- [python-dotenv文档](https://github.com/theskumar/python-dotenv)
- [OpenAI API密钥管理](https://platform.openai.com/api-keys)
- [Azure密钥保管库最佳实践](https://learn.microsoft.com/azure/key-vault/general/best-practices)