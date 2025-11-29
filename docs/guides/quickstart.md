# 🚀 5分钟快速入门指南

## 第一步：环境准备 (1分钟)

### 安装依赖
```bash
pip install -r requirements.txt
```

### 设置Ollama（推荐）
```bash
# 安装Ollama（如果尚未安装）
curl -fsSL https://ollama.ai/install.sh | sh

# 启动Ollama服务
ollama serve

# 拉取测试模型
ollama pull qwen3:0.6b
ollama pull nomic-embed-text:latest
```

## 第二步：运行第一个测试 (2分钟)

### 运行所有测试
```bash
pytest tests/ -v
```

### 运行特定测试用例
```bash
# 运行关键词检查测试
pytest tests/test_llm_evaluations.py -k "TC001" -v

# 运行语义相似度测试  
pytest tests/test_llm_evaluations.py -k "TC002" -v
```

## 第三步：创建你的第一个测试用例 (2分钟)

### 1. 复制模板
```bash
cp test_cases/rag/query-rewrite/TEMPLATE.yaml test_cases/my_first_test.yaml
```

### 2. 修改测试用例
编辑 `my_first_test.yaml`，主要修改：
- `metadata.name`: 测试名称
- `conversation.current_query`: 测试查询
- `expected_response`: 期望的响应

### 3. 运行自定义测试
```bash
pytest tests/ -k "my_first_test" -v
```

## 🎯 核心文件说明

- `tests/test_llm_evaluations.py` - 主要的测试逻辑
- `test_cases/` - 所有测试用例YAML文件
- `src/framework/utils.py` - LLM客户端和工具函数
- `conftest.py` - pytest配置和fixture

## 🔧 常用命令速查

| 命令 | 说明 |
|------|------|
| `pytest tests/ -v` | 运行所有测试 |
| `pytest tests/ -k "TC001"` | 运行特定测试用例 |
| `pytest --html=report.html` | 生成HTML测试报告 |
| `ollama list` | 查看已安装的模型 |
| `ollama pull <model>` | 下载新模型 |

## 🆘 遇到问题？

1. **Ollama连接失败**: 检查 `ollama serve` 是否运行
2. **依赖安装失败**: 确保Python版本 ≥ 3.11
3. **测试失败**: 查看详细错误信息，通常是因为模型未响应

---

⏱️ **恭喜！您已完成5分钟快速入门！**

接下来可以：
- 查看详细的使用指南
- 学习如何编写复杂的测试用例
- 探索多LLM提供商配置