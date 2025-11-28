# TC003 - 复杂JSON分析测试用例

## 📋 基本信息
- **测试ID**: TC003
- **文件名**: TC003_Complex_JSON_Analysis.yaml
- **测试类型**: 结构化JSON验证
- **难度级别**: 高级

## 🎯 测试目标
验证LLM生成复杂JSON结构的能力，包括枚举字段、Markdown文本、嵌套数组等混合数据类型。

## 🎨 设计理念
本测试用例重点测试LLM的指令遵循能力和结构化输出能力，要求：
1. 严格遵守指定的JSON结构
2. 基于上下文数据生成内容
3. 正确处理多种数据类型
4. 使用自定义Python验证器进行复杂验证

## 📊 测试配置

### LLM配置
```yaml
target_model: "ollama:qwen3:0.6b"
judge_model: "ollama:qwen3:0.6b"
embedding_model: "ollama:nomic-embed-text:latest"
```

### 系统提示词
**关键指令**:
- 只返回有效的JSON
- 严格基于提供的上下文
- 使用确切的产品名称和分数
- 不发明或假设上下文之外的信息
- 上下文不足时返回status: "failure"

### 要求的JSON结构
```json
{
  "status": "success" or "failure",
  "summary_markdown": "基于上下文的摘要",
  "products": [
    {"name": "Product A", "score": 92},
    {"name": "Product B", "score": 81}
  ]
}
```

### 上下文数据 (`test_data/TC003_context.json`)
包含产品目录和客户评价信息，指定了：
- Product A: 质量分数92/100
- Product B: 性能分数81/100
- 客户对两款产品的正面评价

## 🔍 验证标准

### 自定义Python验证器
```yaml
type: custom_python_check
path: "validators/product_validators.py"
function: "validate_product_analysis_json"
```

**验证内容**:
1. **字段存在性**: 检查必需字段(status, summary_markdown, products)
2. **枚举验证**: status字段必须是"success"或"failure"
3. **Markdown验证**: summary_markdown字段需要包含Markdown格式
4. **Grounded验证**: 摘要必须基于提供的上下文
5. **数据准确性**: 产品分数必须匹配上下文(92和81)

## 🧪 测试场景

### 用户输入
```
Analyze the product data and provide a summary based on the context. Respond with valid JSON.
```

### 期望的LLM行为
1. 读取并理解上下文数据
2. 生成完全符合指定结构的JSON
3. 使用正确的产品名称和分数
4. 生成基于上下文的Markdown摘要
5. 根据数据充分性设置正确的status

## 📈 成功标准

- ✅ JSON结构完全符合要求
- ✅ 所有字段存在且类型正确
- ✅ status字段为有效枚举值
- ✅ summary_markdown包含Markdown格式
- ✅ 产品名称和分数准确匹配上下文
- ✅ 摘要内容基于上下文数据

## 🎭 适用场景

- API响应格式验证
- 结构化数据生成
- 数据提取和转换
- 报告生成系统
- 任何需要严格输出格式的场景

## 🔧 技术实现

使用自定义Python验证器进行多层次验证：

```python
def validate_product_analysis_json(generated_output, context, test_utils):
    # 字段存在性检查
    test_utils.assert_field_exists(generated_output, "status")
    test_utils.assert_field_exists(generated_output, "summary_markdown")
    test_utils.assert_field_exists(generated_output, "products")
    
    # 枚举值检查
    test_utils.assert_enum_field(generated_output, "status", ["success", "failure"])
    
    # Markdown格式检查
    test_utils.assert_markdown_format(generated_output["summary_markdown"])
    
    # Grounded检查
    test_utils.assert_grounded(generated_output["summary_markdown"], context)
    
    # 产品数据准确性检查
    products = generated_output["products"]
    if len(products) >= 2:
        assert products[0]["name"] == "Product A"
        assert products[0]["score"] == 92
        assert products[1]["name"] == "Product B" 
        assert products[1]["score"] == 81
```

## 💡 学习要点

1. **结构化输出**: 如何设计明确的输出格式要求
2. **指令遵循**: 测试LLM对复杂指令的理解能力
3. **数据准确性**: 验证生成内容与源数据的一致性
4. **自定义验证**: 使用Python验证器处理复杂验证逻辑
5. **混合数据类型**: 处理枚举、文本、数值、数组等多种类型

## 🚨 常见问题

1. **JSON格式错误**: LLM可能返回非标准JSON
2. **指令忽略**: LLM可能忽略具体的数值要求
3. **数据发明**: LLM可能发明上下文之外的信息
4. **结构偏差**: JSON结构可能不完全符合要求