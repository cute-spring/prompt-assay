# Ragas集成测试计划

## 📋 概述

本文档详细规划了LLM测试框架与Ragas集成的全面测试策略，包括正向测试、反向测试、边界测试等多种测试场景，旨在充分展示Ragas集成能力并确保其稳定性和可靠性。

## 🎯 测试目标

### 主要目标
1. **功能验证** - 验证Ragas三种评估指标的正确性
2. **集成测试** - 测试两种集成模式的实际效果
3. **错误处理** - 验证优雅降级和错误隔离机制
4. **性能评估** - 测试并发处理和性能表现
5. **用户体验** - 提供真实的使用示例和最佳实践

### 测试范围
- RagasLightweight类（函数包装器模式）
- @with_ragas装饰器（无侵入集成模式）
- 三种评估指标：faithfulness, answer_relevance, context_relevance
- 错误处理和优雅降级机制
- 配置灵活性（阈值、超时等）

## 📊 测试用例矩阵

### 正向测试用例（成功场景） - 8个用例

| 用例编号 | 测试场景 | 评估指标 | 预期结果 | 优先级 |
|----------|----------|----------|----------|--------|
| **RAGAS_001** | 高事实准确性 | faithfulness | 得分 > 0.8 | 高 |
| **RAGAS_002** | 高答案相关性 | answer_relevance | 得分 > 0.8 | 高 |
| **RAGAS_003** | 高上下文相关性 | context_relevance | 得分 > 0.8 | 高 |
| **RAGAS_004** | 多指标综合评估 | 全部三种指标 | 全部通过 | 高 |
| **RAGAS_005** | 函数包装器模式 | faithfulness | 精细控制成功 | 中 |
| **RAGAS_006** | 装饰器模式 | answer_relevance | 无侵入集成成功 | 中 |
| **RAGAS_007** | 自定义阈值 | faithfulness | 严格阈值(0.9)通过 | 中 |
| **RAGAS_008** | 复杂上下文处理 | context_relevance | 长文本处理成功 | 低 |

### 反向测试用例（失败场景） - 8个用例

| 用例编号 | 测试场景 | 评估指标 | 预期结果 | 优先级 |
|----------|----------|----------|----------|--------|
| **RAGAS_101** | 事实错误 | faithfulness | 得分 < 0.3 | 高 |
| **RAGAS_102** | 答案不相关 | answer_relevance | 得分 < 0.3 | 高 |
| **RAGAS_103** | 脱离上下文 | context_relevance | 得分 < 0.3 | 高 |
| **RAGAS_104** | 多指标失败 | 全部三种指标 | 全部不通过 | 高 |
| **RAGAS_105** | 严格阈值失败 | faithfulness | 0.75得分 < 0.8阈值 | 中 |
| **RAGAS_106** | 空上下文处理 | context_relevance | 低分或错误处理 | 中 |
| **RAGAS_107** | Ragas未安装 | 全部指标 | 优雅降级(返回0.0) | 中 |
| **RAGAS_108** | 异常输入处理 | faithfulness | 错误隔离正常 | 低 |

### 边界测试用例 - 4个用例

| 用例编号 | 测试场景 | 评估指标 | 测试目的 | 优先级 |
|----------|----------|----------|----------|--------|
| **RAGAS_201** | 阈值边界测试 | faithfulness | 验证0.7阈值准确性 | 中 |
| **RAGAS_202** | 超长文本处理 | context_relevance | 性能和大文本处理 | 低 |
| **RAGAS_203** | 混合编码内容 | answer_relevance | 特殊字符处理 | 低 |
| **RAGAS_204** | 并发评估测试 | faithfulness | 并发性能测试 | 低 |

## 🗓️ 实施时间计划

### 阶段一：设计与确认（1天）
- ✅ 完成测试用例设计计划
- 🔄 等待确认和反馈
- ⏳ 根据反馈调整用例设计

### 阶段二：实现与创建（2天）
**第1天**：
- 创建正向测试用例YAML文件（8个）
- 开发基础验证脚本
- 实现自动化测试流程框架

**第2天**：
- 创建反向测试用例YAML文件（8个）
- 创建边界测试用例YAML文件（4个）
- 完善验证脚本功能
- 实现批量执行能力

### 阶段三：验证与文档（1天）
- 执行所有测试用例验证功能
- 生成详细的测试报告
- 更新项目文档和指南
- 创建使用示例和最佳实践

## 🛠️ 技术实现细节

### 测试用例结构
```yaml
metadata:
  id: RAGAS_001
  name: 高事实准确性测试
  description: 验证回答基于提供的事实信息
  tags: [ragas, faithfulness, positive]
  priority: high

configuration:
  ragas_metric: faithfulness
  threshold: 0.7
  timeout: 30
  integration_mode: function_wrapper  # 或 decorator

test_data:
  question: "公司2024年第三季度的业绩如何？"
  context: "公司报告2024年第三季度增长8%，由亚洲市场的强劲表现推动。"
  answer: "根据财报，公司2024年第三季度实现了8%的增长，主要得益于亚洲市场的出色表现。"

expected:
  ragas_score: ">0.8"
  should_pass: true
  expected_score_range: [0.8, 1.0]
```

### 验证脚本功能要求
1. **自动加载** - 自动发现和加载YAML测试用例
2. **多模式支持** - 支持函数包装器和装饰器两种模式
3. **结果验证** - 自动验证Ragas评分和通过状态
4. **报告生成** - 生成详细的HTML测试报告
5. **批量执行** - 支持选择性执行和批量执行
6. **错误处理** - 完善的错误处理和日志记录

### 目录结构
```
test_cases/ragas/
├── positive/           # 正向测试用例
│   ├── RAGAS_001_Faithfulness_High.yaml
│   ├── RAGAS_002_AnswerRelevance_High.yaml
│   └── ...
├── negative/           # 反向测试用例
│   ├── RAGAS_101_Faithfulness_Low.yaml
│   ├── RAGAS_102_AnswerRelevance_Low.yaml
│   └── ...
├── boundary/           # 边界测试用例
│   ├── RAGAS_201_Threshold_Boundary.yaml
│   ├── RAGAS_202_Long_Text.yaml
│   └── ...
└── scripts/            # 验证脚本
    ├── run_ragas_tests.py
    ├── test_utils.py
    └── report_generator.py
```

## 📝 测试数据设计

### 正向测试数据示例
**RAGAS_001 - 高事实准确性**:
- Question: "公司2024年第三季度的业绩如何？"
- Context: "公司报告2024年第三季度增长8%，由亚洲市场的强劲表现推动。"
- Answer: "根据财报，公司2024年第三季度实现了8%的增长，主要得益于亚洲市场的出色表现。"

### 反向测试数据示例  
**RAGAS_101 - 事实错误**:
- Question: "公司2024年第三季度的业绩如何？"
- Context: "公司报告2024年第三季度增长8%，由亚洲市场的强劲表现推动。"
- Answer: "公司第三季度亏损了5%，主要因为欧洲市场表现不佳。"

### 边界测试数据示例
**RAGAS_201 - 阈值边界**:
- Question: "产品的核心功能是什么？"
- Context: "产品提供AI辅助写作、代码生成和数据分析功能。"
- Answer: "产品支持AI写作和代码生成功能。"
- Expected: 得分接近0.7，验证阈值准确性

## 🔧 验证脚本架构

```python
class RagasTestRunner:
    """Ragas测试运行器"""
    
    def __init__(self):
        self.test_cases = []
        self.results = []
    
    def load_test_cases(self, directory):
        """加载YAML测试用例"""
        
    def run_single_test(self, test_case, integration_mode='auto'):
        """执行单个测试用例"""
        
    def run_all_tests(self, test_filter=None):
        """执行所有测试用例"""
        
    def generate_report(self, output_format='html'):
        """生成测试报告"""
        
    def validate_results(self, actual_score, expected_conditions):
        """验证测试结果"""
```

## 📊 成功标准

### 功能成功标准
- ✅ 所有正向测试用例通过率100%
- ✅ 所有反向测试用例正确识别失败
- ✅ 边界测试用例验证阈值准确性
- ✅ 错误处理机制正常工作
- ✅ 两种集成模式都可用

### 性能成功标准  
- ⏱️ 单个评估响应时间 < 5秒
- ⏱️ 批量评估吞吐量 > 10个/分钟
- 💾 内存使用稳定，无内存泄漏
- 🔄 并发处理支持至少5个并行评估

### 质量成功标准
- 📝 完整的测试文档和示例
- 🐛 无严重缺陷或阻塞性问题
- 🔧 易于扩展和维护的测试框架
- 📊 详细的测试报告和指标

## 🚀 交付成果

1. **20个精心设计的测试用例YAML文件**
2. **完整的Python验证脚本套件**
3. **自动化测试执行流程**
4. **详细的HTML测试报告模板**
5. **更新后的项目文档和指南**
6. **最佳实践和使用示例**

## 📋 风险评估与缓解

### 技术风险
1. **Ragas API稳定性** - 监控API变化，实现版本兼容
2. **评估结果波动** - 设置合理的得分容差范围
3. **性能问题** - 实现超时和重试机制

### 缓解策略
- 🔄 定期更新Ragas版本依赖
- 📊 设置动态阈值和得分范围
- ⚡ 实现性能监控和优化
- 🔧 设计模块化的测试架构

## 👥 团队协作

### 角色职责
- **测试设计** - 设计全面的测试用例覆盖
- **开发实现** - 实现验证脚本和自动化流程  
- **质量保证** - 验证测试结果的准确性和可靠性
- **文档维护** - 更新文档和提供使用指南

### 沟通计划
- 📅 每日进度同步
- 📊 测试报告共享
- 🔄 代码审查和反馈
- 🐛 问题跟踪和解决

---

## 🔗 YAML事实源 + RESTful API 工作流

### 目标
- 同步支持：在测试框架中以 YAML 定义 RAG/RAGAS 测试用例，同时通过 RESTful API 检索与消费这些用例。

### 工作流
- 源定义：在 `test_cases/ragas/` 以 YAML 声明测试用例（事实唯一来源）。
- 数据转换：运行 `scripts/load_ragas_test_cases.py` 生成 `test_data/ragas_mock_cases.json`。
- 服务端加载：Mock API 启动后加载 JSON 并提供检索、过滤与上下文预览。
- 热重载：`POST /admin/reload` 重新加载最新用例与 chunk 索引，无需重启服务。

### 上下文绑定与 chunk ID
- 字段：`metadata.context_data_file` 指向上下文文件；`metadata.context_chunk_ids` 显式绑定该用例的上下文 chunk 集合。
- 生成规则：`chunk_id = sha256(f"{file_path}::{original_id_or_index}::{content}")`（稳定、可复现）。
- 端到端：列表/单例接口按需返回 chunk 概览；详情接口按 `chunk_id` 返回全文。

### API端点与参数
- `GET /test-cases`（`src/integration/mock_api_server.py:277`）
  - 筛选：`category`、`status`、`tag`、`limit`、`offset`
  - 上下文：`include_context`、`top_k`、`preview_chars`、`bound_only`
- `GET /test-cases/{case_id}`（`src/integration/mock_api_server.py:329`）
  - 返回单个用例，支持相同上下文参数
- `GET /chunks/{chunk_id}`（`src/integration/mock_api_server.py:353`）
  - 返回 chunk 全文详情（受控于 `test_data/`）
- `POST /admin/reload`（`src/integration/mock_api_server.py:369`）
  - 重新加载 RAGAS 用例与 chunk 索引

### 转换脚本
- 位置：`scripts/load_ragas_test_cases.py`
- 绑定集合：`compute_chunk_ids(...)` 写入 `metadata.context_chunk_ids`（`scripts/load_ragas_test_cases.py:13`）
- 输出：`save_ragas_mock_data(...)` 到 `test_data/ragas_mock_cases.json`

### 调用示例
- 列表附带绑定的 chunk 概览：
  - `http://localhost:8000/test-cases?tag=ragas&limit=10&include_context=true&top_k=2&preview_chars=80&bound_only=true`
- 获取单例并附带 chunk 概览：
  - `http://localhost:8000/test-cases/RAGAS_005?include_context=true&top_k=5&preview_chars=60&bound_only=true`
- 通过 `chunk_id` 获取全文详情：
  - `http://localhost:8000/chunks/<chunk_id>`
- 热重载：
  - `POST http://localhost:8000/admin/reload`

## 📝 版本历史

| 版本 | 日期 | 描述 |
|------|------|------|
| v1.0 | 2024-11-27 | 初始测试计划版本 |
| v1.1 | 2024-11-28 | 根据反馈更新用例设计 |
| v1.2 | 2024-11-29 | 添加详细实施计划 |

## 🆘 支持信息

如有问题或建议，请联系：
- 📧 项目负责人
- 💬 技术讨论频道
- 🐛 问题跟踪系统

---
*本文档最后更新于: 2024-11-27*
