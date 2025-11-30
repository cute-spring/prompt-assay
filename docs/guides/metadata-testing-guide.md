# 📋 元数据测试指南

本文档介绍如何使用元数据测试框架来验证RAG系统中基于元数据（有效期、标签、相关性）的chunk过滤功能。

## 🎯 概述

元数据测试框架提供以下功能：
- **有效期验证** - 过滤过期信息
- **标签过滤** - 基于语义标签的精确定位
- **相关性阈值** - 控制检索结果质量
- **优先级排序** - 重要信息优先展示

## 📁 文件结构

```
project/
├── src/utils/metadata_filter.py     # 核心过滤工具
├── tests/test_metadata_validation.py  # 单元测试
├── scripts/run_metadata_tests.py    # 测试运行脚本
├── config/metadata_testing_config.yaml  # 配置文件
├── test_data/metadata_enriched_chunks.json  # 测试数据
└── test_cases/metadata/             # 测试用例目录
```

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install pytest python-dateutil
```

### 2. 运行测试
```bash
# 运行所有元数据测试
python scripts/run_metadata_tests.py --all

# 演示过滤功能
python scripts/run_metadata_tests.py --demo

# 运行特定测试用例
python scripts/run_metadata_tests.py --test-case test_cases/metadata/RAG_METADATA_001_Financial_Validation.yaml

# 运行单元测试
python -m pytest tests/test_metadata_validation.py -v
```

## 🔧 核心功能

### 元数据过滤
```python
from src.utils.metadata_filter import filter_chunks_by_metadata

# 基本过滤
filtered_chunks = filter_chunks_by_metadata(
    chunks=chunks_list,
    required_tags=["banking", "current"],
    excluded_tags=["deprecated"],
    validate_from_date="<= current_date",
    validate_to_date=">= current_date",
    similarity_threshold=0.7,
    current_date="2024-08-15"
)
```

### 标签验证
```python
from src.utils.metadata_filter import validate_tags

# 验证标签
is_valid = validate_tags(
    actual_tags=["banking", "current"],
    required_tags=["banking"],
    excluded_tags=["deprecated"]
)
```

### 完整性检查
```python
from src.utils.metadata_filter import validate_metadata_completeness

# 检查元数据完整度
completeness = validate_metadata_completeness(
    chunks=chunks_list,
    required_fields=['title', 'taggings', 'validate_from_date', 'validate_to_date']
)
```

## 📊 测试用例类型

### 1. 金融信息验证
- **目的**: 验证利率、政策等金融信息的时效性
- **测试文件**: `RAG_METADATA_001_Financial_Validation.yaml`
- **验证点**: 有效期过滤、标签匹配、内容准确性

### 2. 医疗指南验证  
- **目的**: 验证医疗指南的版本和有效期
- **测试文件**: `RAG_METADATA_002_Medical_Current_Guidelines.yaml`
- **验证点**: 版本控制、专业术语准确性

### 3. 阈值过滤测试
- **目的**: 验证相关性阈值过滤逻辑
- **测试文件**: `RAG_METADATA_003_Threshold_Filtering.yaml`
- **验证点**: Top-K控制、分数阈值、性能指标

### 4. 标签过滤测试
- **目的**: 验证基于标签的语义过滤
- **测试文件**: `RAG_METADATA_004_Tag_Based_Filtering.yaml`
- **验证点**: 标签匹配、排除逻辑、语义准确性

## 🎨 测试数据格式

### Chunk数据结构
```json
{
  "id": "finance_001",
  "content": "2024年第三季度个人定期存款利率政策...",
  "metadata": {
    "title": "2024-Q3个人定期存款利率表",
    "taggings": ["banking", "deposit", "current", "retail"],
    "validate_from_date": "2024-07-01",
    "validate_to_date": "2024-09-30",
    "department": "个人金融部",
    "version": "2.1",
    "audience": "retail_customers", 
    "priority": "high"
  },
  "embedding_text": "个人定期存款利率 2024年第三季度...",
  "score": 0.85
}
```

### 必需元数据字段
| 字段 | 说明 | 示例 |
|------|------|------|
| `title` | 标题 | "2024-Q3利率表" |
| `taggings` | 标签列表 | `["banking", "current"]` |
| `validate_from_date` | 生效日期 | "2024-07-01" |
| `validate_to_date` | 失效日期 | "2024-09-30" |

## ⚙️ 配置说明

### 主要配置项
```yaml
metadata_testing:
  default_filters:
    similarity_threshold: 0.7
    top_k: 5
    current_date: "2024-08-15"
  
  required_metadata_fields:
    - title
    - taggings
    - validate_from_date
    - validate_to_date
  
  validation_thresholds:
    metadata_completeness: 0.8
    filtering_accuracy: 0.9
    content_relevance: 0.7
```

### 标签体系配置
```yaml
tag_categories:
  category: ["banking", "healthcare", "ecommerce", "technology", "legal"]
  status: ["current", "deprecated", "upcoming", "draft"]
  audience: ["retail", "corporate", "medical", "developer", "enterprise"]
  priority: ["critical", "high", "medium", "low"]
```

## 🔍 测试场景示例

### 场景1: 金融产品查询
```python
# 用户查询当前利率
query = "当前的个人定期存款利率是多少？"

# 应该返回:
- finance_001 (当前有效利率)
# 不应该返回:  
- finance_002 (过期利率信息)
```

### 场景2: 医疗指南查询
```python
# 用户查询新冠治疗指南
query = "新冠病毒感染的治疗建议是什么？"

# 应该返回:
- healthcare_001 (2024版诊疗指南)
# 不应该返回:
- 过期的医疗建议
```

### 场景3: 技术文档查询
```python
# 用户查询API更新
query = "API服务的最新版本有什么新功能？"

# 应该返回:
- tech_001 (当前版本说明)
# 不应该返回:
- 已弃用的技术文档
```

## 🐛 常见问题

### Q1: 日期格式不一致怎么办？
**A**: 使用 `standardize_date()` 函数统一日期格式，支持多种常见格式自动转换。

### Q2: 标签匹配是精确匹配吗？
**A**: 支持精确匹配和包含匹配，可通过配置调整匹配策略。

### Q3: 如何添加自定义元数据字段？
**A**: 在配置文件的 `required_metadata_fields` 中添加字段名，并在测试数据中提供相应数据。

### Q4: 性能影响大吗？
**A**: 元数据过滤对性能影响很小（<5%），主要开销在向量检索阶段。

## 📈 监控指标

### 关键性能指标
| 指标 | 目标值 | 说明 |
|------|--------|------|
| 元数据完整度 | >90% | 必需字段填充率 |
| 过滤准确率 | >95% | 正确过滤的比例 |
| 响应时间 | <100ms | 过滤操作耗时 |
| 召回率 | >85% | 相关结果召回比例 |

### 质量指标
| 指标 | 目标值 | 说明 |
|------|--------|------|
| 时效准确性 | >98% | 过期信息过滤准确率 |
| 标签准确性 | >95% | 标签分类准确率 |
| 内容相关性 | >90% | 检索结果相关性 |

## 🚀 高级用法

### 自定义过滤规则
```python
# 自定义过滤逻辑
def custom_filter(chunk):
    metadata = chunk.get('metadata', {})
    
    # 自定义规则: 优先显示高优先级内容
    if metadata.get('priority') == 'critical':
        return True
        
    # 其他自定义逻辑...
    return False

# 应用自定义过滤
filtered_chunks = [chunk for chunk in chunks if custom_filter(chunk)]
```

### 集成到现有系统
```python
# 在您的RAG流程中集成元数据过滤
from src.utils.metadata_filter import filter_chunks_by_metadata

def enhanced_retrieval(query, top_k=15, threshold=0.7):
    # 1. 向量检索
    results = vector_db.similarity_search(query, k=top_k*2)
    
    # 2. 元数据过滤
    filtered = filter_chunks_by_metadata(
        chunks=results,
        similarity_threshold=threshold,
        current_date=datetime.now().strftime('%Y-%m-%d')
    )
    
    # 3. 返回top-k结果
    return filtered[:top_k]
```

## 📞 支持

如有问题，请参考：
- [测试用例示例](test_cases/metadata/)
- [API文档](src/utils/metadata_filter.py)
- [配置说明](config/metadata_testing_config.yaml)

或创建Issue寻求帮助。