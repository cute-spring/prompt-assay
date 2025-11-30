# 📋 测试用例模板详细说明

## 概述
本文档详细解释RAG查询重写测试用例YAML模板的每个字段含义和使用方法。

## 模板结构总览

```yaml
metadata:           # 元数据信息
conversation:       # 对话上下文  
corpus_spec:        # 知识库配置
rewrite_spec:       # 重写规范（实际用例中使用）
validation:         # 验证标准
retrieval_eval:     # 检索评估
ragas_eval:         # RAGAS评估
financial_specific: # 金融特定要求
performance:        # 性能要求
environment:        # 环境配置
regulatory_requirements: # 监管要求
```

## 📊 字段详细说明

### 1. metadata - 元数据部分

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `id` | ✅ | string | 测试用例唯一标识符 | `RQR_201` |
| `name` | ✅ | string | 测试用例描述性名称 | `"银行存款利率查询"` |
| `category` | ✅ | string | 功能类别 | `"financial_banking"` |
| `priority` | ✅ | string | 优先级 | `"high"` / `"medium"` / `"low"` |
| `tags` | ❌ | array | 功能标签列表 | `[financial, banking, deposit]` |
| `description` | ❌ | string | 测试目标和场景说明 | `"测试银行存款利率相关查询的重写和检索效果"` |

### 2. conversation - 对话上下文

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `history` | ❌ | array | 对话历史记录 | `[{role: "user", content: "我想了解存款产品"}]` |
| `current_query` | ✅ | string | 需要重写的当前查询 | `"定期利率多少？"` |

### 3. corpus_spec - 知识库配置

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `domain` | ✅ | string | 知识库所属领域 | `"金融银行业"` |
| `index_language` | ✅ | string | 索引语言 | `"zh"` / `"en"` |
| `context_data_file` | ✅ | string | 测试数据JSON文件路径 | `"test_data/financial/banking_deposits.json"` |
| `gold_chunk_ids` | ❌ | array | 预期检索到的标准文档ID | `["deposit_term_rates_001"]` |

### 4. rewrite_spec - 重写规范

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `expected_rewrite` | ✅ | string | 预期重写结果 | `"银行定期存款利率；定期存款年化收益"` |
| `constraints.must_include` | ❌ | array | 必须包含的术语 | `["定期存款", "利率"]` |
| `constraints.must_exclude` | ❌ | array | 必须排除的术语 | `["活期", "贷款"]` |
| `constraints.financial_terms` | ❌ | object | 金融术语映射 | `{利率: ["利息", "收益率"]}` |

### 5. retrieval_eval - 检索评估

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `top_k` | ✅ | integer | 检索前K个文档 | `5` |
| `metrics.recall_at_k_min` | ✅ | number | 最小召回率 | `0.9` |
| `metrics.precision_at_k_min` | ✅ | number | 最小精确率 | `0.8` |
| `metrics.mrr_min` | ✅ | number | 最小平均倒数排名 | `0.85` |
| `metrics.ndcg_min` | ✅ | number | 最小标准化折损累计增益 | `0.88` |

### 6. ragas_eval - RAGAS评估

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `enabled` | ✅ | boolean | 是否启用RAGAS评估 | `true` |
| `metrics.context_relevance_min` | ✅ | number | 最小上下文相关性 | `0.9` |
| `metrics.answer_relevance_min` | ✅ | number | 最小答案相关性 | `0.9` |
| `metrics.faithfulness_min` | ✅ | number | 最小忠实度 | `0.92` |

### 7. financial_specific - 金融特定要求

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `regulatory_compliance` | ✅ | boolean | 监管合规性 | `true` |
| `risk_disclosure` | ✅ | boolean | 风险披露要求 | `true` |
| `appropriateness_check` | ✅ | boolean | 适当性检查 | `true` |
| `data_privacy` | ✅ | boolean | 数据隐私保护 | `true` |
| `disclaimer_required` | ✅ | boolean | 需要免责声明 | `true` |

### 8. regulatory_requirements - 监管要求

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| - | ✅ | string | 监管要求条目 | `"需包含风险提示"` |
| - | ✅ | string | 监管要求条目 | `"必须包含'投资有风险'的提示"` |

## 🎯 实际用例示例分析

以 `RQR_201_Banking_Deposit_Rates.yaml` 为例：

```yaml
# 对话上下文：模拟真实用户查询场景
conversation:
  history:
    - role: user
      content: "我想了解存款产品"
    - role: assistant  
      content: "我们提供活期存款、定期存款、大额存单等多种存款产品"
  current_query: "定期利率多少？"

# 重写规范：明确期望的重写结果和约束
rewrite_spec:
  expected_rewrite: "银行定期存款利率；定期存款年化收益；各期限定存利率表"
  constraints:
    - must_include: ["定期存款", "利率", "年化"]
    - must_exclude: ["活期", "贷款"]

# 监管要求：确保金融合规性
regulatory_requirements:
  - "需包含风险提示"
  - "必须包含'投资有风险'的提示"
```

## 🔧 最佳实践

1. **命名规范**: 使用 `RQR_<编号>_<功能>_<领域>.yaml` 格式
2. **优先级设置**: 核心功能设为 `high`，实验性功能设为 `low`
3. **标签使用**: 添加相关标签便于筛选和管理
4. **监管要求**: 金融领域测试必须包含风险提示
5. **性能指标**: 设置合理的性能阈值

## 📝 模板使用流程

1. 复制 `TEMPLATE.yaml` 到新文件
2. 修改 `metadata` 部分的基本信息
3. 设置 `conversation` 对话上下文
4. 配置 `corpus_spec` 知识库信息
5. 定义 `rewrite_spec` 重写期望
6. 设置评估指标和性能要求
7. 添加领域特定的监管要求
8. 运行测试验证用例效果

通过遵循这个模板，您可以创建标准化、可维护的测试用例，确保测试的一致性和可靠性。

## 🔗 RAG/RAGAS 扩展：上下文绑定与 API 检索

- 上下文字段：
  - `corpus_spec.context_data_file` 指向上下文数据文件（JSON）。
  - 可选 `metadata.context_chunk_ids` 显式绑定用于评估的 chunk ID 集合（稳定可复现）。
- chunk ID 生成规则：`sha256(f"{file_path}::{original_id_or_index}::{content}")`。
- REST API 端点（Mock）：
  - `GET /test-cases` 支持 `include_context`、`top_k`、`preview_chars`、`bound_only` 参数。
  - `GET /test-cases/{case_id}` 返回单个用例，支持相同上下文参数。
  - `GET /chunks/{chunk_id}` 返回 chunk 全文详情（受控于 `test_data/`）。
  - `POST /admin/reload` 重新加载最新用例与 chunk 索引。
- 转换脚本：`scripts/load_ragas_test_cases.py` 会读取 YAML、写入 `test_data/ragas_mock_cases.json`，并在存在 `context_data_file` 时生成 `metadata.context_chunk_ids`。
