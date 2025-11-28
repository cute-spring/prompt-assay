# TC015 - Azure OpenAI集成测试

## 1. 基本信息
- **测试ID**: TC015
- **测试名称**: Azure OpenAI集成测试
- **测试难度**: 高级
- **创建日期**: 2024-11-27
- **最后更新**: 2024-11-27

## 2. 测试目标
验证Azure OpenAI客户端的功能完整性和API集成正确性，确保能够成功连接Azure OpenAI服务并获取有效的响应。

## 3. 设计理念
本测试用例专门设计用于验证与Azure OpenAI服务的集成，重点测试：
- Azure特定配置参数的正确处理
- 模型部署名称的映射机制
- Azure身份验证流程
- 响应格式的合规性检查

## 4. 测试配置
```yaml
test_id: TC015
description: Azure OpenAI集成测试 - 验证Azure OpenAI客户端功能
target_model: "azure-openai:gpt-4.1"
judge_model: "azure-openai:gpt-4.1" 
embedding_model: "azure-openai:text-embedding-ada-002"
system_prompt: |
  你是一个有用的助手。请以JSON格式返回响应：
  {
    "status": "success",
    "message": "简短回复"
  }
context_data_file: "test_data/ecommerce_products.json"
user_input: "请说'Hello World'"
evaluation_criteria:
  - type: keyword_check
    must_contain: ["Hello", "World"]
    must_not_contain: ["错误", "失败"]
    field: "message"
```

## 5. 验证标准

### 5.1 关键词检查
- **必须包含**: ["Hello", "World"]
- **必须不包含**: ["错误", "失败"]
- **检查字段**: message

### 5.2 响应格式验证
- 响应必须是有效的JSON格式
- 必须包含status和message字段
- status字段值必须为"success"

## 6. 测试场景

### 6.1 正常流程
1. 初始化AzureOpenAIClient客户端
2. 加载电商产品上下文数据
3. 发送用户输入"请说'Hello World'"
4. 接收并解析模型响应
5. 验证响应格式和内容

### 6.2 预期行为
- Azure OpenAI服务应成功响应
- 响应内容应包含"Hello World"
- 响应格式应符合JSON规范
- 不应出现错误信息或异常

## 7. 成功标准
- ✅ Azure OpenAI客户端成功初始化
- ✅ 模型响应时间在合理范围内
- ✅ 响应包含预期的关键词"Hello World"
- ✅ 响应格式符合JSON规范
- ✅ 没有出现身份验证或连接错误

## 8. 适用场景
- Azure OpenAI服务集成验证
- 生产环境部署前的功能测试
- 持续集成流水线中的API测试
- 多区域部署的兼容性测试

## 9. 技术实现

### 9.1 客户端配置
```python
# Azure OpenAI客户端初始化
client = AzureOpenAIClient(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_base=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    deployment_name="gpt-4.1",
    embedding_deployment="text-embedding-ada-002"
)
```

### 9.2 环境变量要求
```bash
AZURE_OPENAI_API_KEY=your_azure_api_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

## 10. 学习要点

### 10.1 Azure特定配置
- Azure OpenAI使用部署名称(deployment_name)而非模型名称
- 需要配置API终结点(api_base)和API版本(api_version)
- 嵌入模型也需要单独的部署名称

### 10.2 错误处理
- 网络超时和重试机制
- 身份验证失败的错误处理
- 配额限制和速率限制处理

### 10.3 最佳实践
- 使用环境变量管理敏感配置
- 实现适当的重试逻辑
- 监控API使用量和成本

## 11. 相关文档
- [Azure OpenAI官方文档](https://learn.microsoft.com/azure/ai-services/openai/)
- [Azure OpenAI Python SDK](https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/openai/azure-openai)
- [环境变量配置指南](../guides/environment_variables.md)

## 12. 测试状态
- **当前状态**: 活跃
- **最后测试结果**: 成功
- **测试频率**: 每次部署前执行