# 🆘 故障排除手册

## 概述
本文档提供LLM测试框架常见问题的诊断和解决方案。

## 🔍 快速诊断流程

```
问题出现 → 查看错误信息 → 根据错误类型选择解决方案 → 验证修复
```

## 🚨 常见问题分类

### 1. Ollama连接问题

#### 症状：`ConnectionError` 或 `TimeoutError`
```bash
# 错误示例
ConnectionError: HTTPConnectionPool(host='localhost', port=11434)
```

**解决方案：**
1. 检查Ollama服务是否运行
```bash
ollama serve
# 或者
ps aux | grep ollama
```

2. 验证Ollama连接
```bash
curl http://localhost:11434/api/tags
```

3. 检查防火墙设置
```bash
# 检查端口11434是否开放
lsof -i :11434
```

### 2. 模型未找到错误

#### 症状：`ModelNotFoundError`
```bash
# 错误示例
Error: model 'qwen3:0.6b' not found
```

**解决方案：**
1. 列出已安装模型
```bash
ollama list
```

2. 拉取缺失模型
```bash
ollama pull qwen3:0.6b
ollama pull nomic-embed-text:latest
```

3. 检查模型名称拼写
```bash
# 查看所有可用模型
ollama list
```

### 3. 依赖安装问题

#### 症状：`ModuleNotFoundError` 或 `ImportError`
```bash
# 错误示例
ModuleNotFoundError: No module named 'google.generativeai'
```

**解决方案：**
1. 重新安装依赖
```bash
pip install -r requirements.txt
```

2. 检查Python版本
```bash
python --version  # 需要 ≥ 3.11
```

3. 使用虚拟环境
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. 测试用例解析错误

#### 症状：`YAMLError` 或配置文件错误
```bash
# 错误示例
yaml.scanner.ScannerError: mapping values are not allowed here
```

**解决方案：**
1. 验证YAML语法
```bash
# 使用在线YAML验证器检查语法
python -c "import yaml; yaml.safe_load(open('test_cases/your_file.yaml'))"
```

2. 检查缩进和格式
```yaml
# 正确示例
metadata:
  id: "TEST_001"  # 使用空格缩进
  name: "Test Case"
```

3. 验证必填字段
```yaml
# 确保所有必填字段都存在
metadata:
  id: "TEST_001"     # 必填
  name: "Test Case"  # 必填
  category: "test"    # 必填
```

### 5. 性能问题

#### 症状：测试运行缓慢或超时
```bash
# 错误示例
TimeoutError: Request timed out after 30000ms
```

**解决方案：**
1. 调整超时设置
```yaml
performance:
  max_response_time_ms: 60000  # 增加超时时间
  max_retrieval_time_ms: 10000
```

2. 检查模型性能
```bash
# 测试模型响应速度
ollama run qwen3:0.6b "Hello"
```

3. 优化测试数据大小
```yaml
# 减少测试数据量
corpus_spec:
  gold_chunk_ids: ["doc1", "doc2"]  # 只包含必要文档
```

### 6. 评估指标失败

#### 症状：测试通过但评估指标不达标
```bash
# 测试通过但指标低于阈值
recall_at_k: 0.75 (min: 0.9)
```

**解决方案：**
1. 调整评估阈值
```yaml
retrieval_eval:
  metrics:
    recall_at_k_min: 0.8  # 降低阈值
```

2. 优化测试数据
```bash
# 检查测试数据质量
cat test_data/financial/banking_deposits.json | jq '.[].content'
```

3. 改进查询重写
```yaml
rewrite_spec:
  expected_rewrite: "更精确的重写查询"
  constraints:
    must_include: ["关键术语1", "关键术语2"]
```

## 🛠️ 调试技巧

### 1. 启用详细日志
```bash
# 设置调试模式
export LLM_TEST_DEBUG=true
export LLM_TEST_LOG_LEVEL=DEBUG

# 运行测试
pytest tests/ -v -s
```

### 2. 检查环境变量
```bash
# 查看所有环境变量
env | grep LLM
env | grep OPENAI
env | grep AZURE
```

### 3. 测试单个组件
```bash
# 测试Ollama连接
python -c "
import requests
try:
    response = requests.get('http://localhost:11434/api/tags', timeout=5)
    print('Ollama连接正常')
except Exception as e:
    print(f'Ollama连接失败: {e}')
"
```

### 4. 检查测试数据
```bash
# 验证测试数据文件
ls -la test_data/
cat test_data/financial/banking_deposits.json | head -5
```

## 📋 常见错误代码表

| 错误代码 | 含义 | 解决方案 |
|----------|------|----------|
| `ERR_OLLAMA_CONNECTION` | Ollama连接失败 | 检查 `ollama serve` |
| `ERR_MODEL_NOT_FOUND` | 模型未找到 | 运行 `ollama pull <model>` |
| `ERR_TIMEOUT` | 请求超时 | 增加超时时间或检查网络 |
| `ERR_YAML_SYNTAX` | YAML语法错误 | 验证YAML文件格式 |
| `ERR_DEPENDENCY` | 依赖缺失 | 重新安装 requirements.txt |
| `ERR_ENV_VAR` | 环境变量缺失 | 检查 .env 文件设置 |

## 🔄 问题上报流程

1. **收集信息**
   - 错误消息全文
   - 测试用例文件
   - 环境信息 (`python --version`, `ollama list`)
   - 日志文件

2. **重现问题**
   ```bash
   # 最小化重现步骤
   pytest tests/test_llm_evaluations.py -k "TC001" -v
   ```

3. **检查文档**
   - 查看本故障排除手册
   - 检查 README.md 更新
   - 查看相关技术文档

4. **寻求帮助**
   - 提供完整错误信息
   - 描述重现步骤
   - 附上相关配置文件

## 🎯 预防措施

1. **定期更新**
```bash
# 更新Ollama模型
ollama pull qwen3:0.6b

# 更新Python依赖
pip install -U -r requirements.txt
```

2. **备份配置**
```bash
# 备份重要配置文件
cp test_cases/important_test.yaml test_cases/backup/
```

3. **监控系统资源**
```bash
# 检查系统资源使用情况
top  # CPU和内存
df -h  # 磁盘空间
```

---

💡 **提示**: 如果问题仍然存在，请提供完整的错误信息和重现步骤，以便进一步诊断。