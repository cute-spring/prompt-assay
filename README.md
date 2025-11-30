# LLM Testing Framework

一个全面的自动化测试框架，用于评估大型语言模型(LLM)的输出质量、准确性和可靠性。支持多种LLM提供商和测试用例类型，包含完整的CI/CD集成和Mock测试基础设施。

## 🚀 功能特性

### 🔌 多LLM提供商支持
- **Ollama** - 本地模型部署
- **Azure OpenAI** - GPT-4.1, GPT-5等企业级模型
- **OpenAI** - GPT-4-turbo, embedding模型
- **Google Gemini** - Google AI模型
- **Mock LLM** - 完全模拟的测试环境，支持离线测试

### 🧪 测试用例类型
- **关键词检查** - 验证输出包含特定业务关键词
- **语义相似度** - 使用embedding计算文本相似度
- **事实准确性** - 检测虚构或错误信息
- **一致性检查** - 确保输出内容自洽
- **上下文基础** - 验证输出基于提供的上下文
- **样式检查** - 检查写作风格符合要求
- **毒性检测** - 识别不当或有害内容
- **RAG评估** - 检索增强生成质量验证
- **元数据验证** - 内容元数据完整性检查

### 📊 测试基础设施
- **Mock API服务器** - 完整的API模拟环境
- **预期失败处理** - 智能区分预期失败和真实错误
- **CI/CD集成** - GitHub Actions自动化测试流水线
- **HTML测试报告** - 详细的测试结果统计和可视化
- **批量测试运行器** - 支持大规模测试用例执行

## 🛠️ 技术栈

- **语言**: Python 3.11+
- **测试框架**: Pytest
- **配置格式**: YAML
- **LLM SDK**: openai, google-generativeai
- **依赖管理**: pip + requirements.txt
- **CI/CD**: GitHub Actions
- **Mock测试**: 自定义Mock LLM客户端
- **API模拟**: FastAPI Mock服务器
- **向量数据库**: Mock文本客户端

## 📦 安装

### 前置要求
- Python 3.11或更高版本
- pip包管理器
- Ollama (如需本地模型测试)

### 安装步骤

1. **克隆仓库**
```bash
git clone <repository-url>
cd prompt-assay
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **设置环境变量** (可选)
```bash
# Azure OpenAI
export AZURE_OPENAI_API_KEY="your-azure-key"
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"

# OpenAI
export OPENAI_API_KEY="sk-..."

# Google Gemini
export GOOGLE_API_KEY="AIzaSy..."

# Ollama (默认)
export OLLAMA_HOST="http://localhost:11434"
```

## 🚀 快速开始

### 运行所有测试
```bash
python -m pytest tests/ -v
```

### 运行Mock测试（离线模式）
```bash
# 使用Mock LLM进行离线测试
python -m pytest tests/test_llm_evaluations.py -v

# 运行RAG评估测试
python -m pytest tests/test_rag_query_rewrite.py -v

# 运行元数据验证测试
python -m pytest tests/test_metadata_validation.py -v
```

### 启动Mock API服务器
```bash
# 启动Mock API服务器 (端口8000)
python -c "from src.integration.mock_api_server import run_server; run_server(host='0.0.0.0', port=8000)"

# 测试API集成
python examples/real_api_integration_demo.py
```

### 生成HTML报告
```bash
python -m pytest tests/ -v --html=test_reports/report.html
```

### CI/CD集成
项目已配置GitHub Actions CI/CD流水线，自动运行：
- 单元测试和集成测试
- Mock LLM验证测试
- API集成测试
- 测试报告生成

## 📁 项目结构

```
prompt-assay/
├── .github/workflows/    # CI/CD配置
│   └── ci.yml           # GitHub Actions流水线
├── src/                  # 源代码
│   ├── framework/        # 核心框架代码
│   │   └── utils.py      # LLM客户端和工具函数
│   ├── integration/      # 集成模块
│   │   ├── mock_api_server.py    # Mock API服务器
│   │   ├── batch_test_runner.py  # 批量测试运行器
│   │   ├── data_adapter.py       # 数据适配器
│   │   └── database_client.py    # 数据库客户端
│   ├── testing/         # 测试基础设施
│   │   └── mock_llm.py  # Mock LLM客户端
│   ├── utils/           # 工具模块
│   │   └── metadata_filter.py    # 元数据过滤器
│   └── vector_db/       # 向量数据库
│       ├── __init__.py
│       └── mock_text_client.py   # Mock文本客户端
├── tests/               # 测试代码
│   ├── test_llm_evaluations.py      # LLM评估测试
│   ├── test_rag_query_rewrite.py    # RAG重写测试
│   ├── test_metadata_validation.py  # 元数据验证测试
│   └── conftest.py      # Pytest配置
├── test_cases/          # 测试用例
│   ├── metadata/        # 元数据测试用例
│   ├── ragas/           # RAG评估测试用例
│   │   ├── positive/    # 正向测试用例
│   │   ├── negative/    # 负向测试用例
│   │   └── boundary/    # 边界测试用例
│   └── TC*.yaml         # 基础测试用例
├── test_data/           # 测试数据
│   ├── financial/       # 金融领域测试数据
│   └── *.json           # 其他测试数据
├── examples/            # 示例代码
│   ├── real_api_integration_demo.py    # API集成演示
│   ├── mock_api_usage.py               # Mock API使用示例
│   └── test_ragas_mock_api.py          # RAGAS Mock测试
├── scripts/             # 工具脚本
│   ├── load_ragas_test_cases.py        # RAG测试用例加载
│   └── run_metadata_tests.py           # 元数据测试运行
├── config/              # 配置文件
│   ├── api_config.yaml                 # API配置
│   └── metadata_testing_config.yaml    # 元数据测试配置
├── requirements.txt     # Python依赖
├── conftest.py          # Pytest配置
├── generate_html_report.py # HTML报告生成
├── LLM测试框架技术方案.md   # 技术架构文档
├── 项目进度报告.md          # 项目状态报告
└── README.md            # 本项目说明
```

## 🧪 测试用例说明

### 成功测试用例
- **TC001_Keyword_Check.yaml** - 关键词匹配验证
- **TC002_Semantic_Similarity.yaml** - 语义相似度验证
- **TC005_Style_Check.yaml** - 写作风格验证
- **TC008_Fact_Accuracy_Check.yaml** - 事实准确性验证
- **TC009_Consistency_Check.yaml** - 一致性验证

### 特意设计的失败用例 ✅ (请勿修复)
- **TC011_Keyword_Check_Failed.yaml** - 关键词缺失验证
- **TC012_Semantic_Similarity_Failed.yaml** - 低相似度验证
- **TC013_Grounding_Check_Failed.yaml** - 虚构信息验证
- **TC014_Style_Check_Failed.yaml** - 不专业语言验证

### 新LLM提供商测试
- **TC015_Azure_OpenAI_Test.yaml** - Azure OpenAI集成验证
- **TC016_OpenAI_Test.yaml** - OpenAI集成验证

### RAG评估测试用例 (RAGAS标准)
- **RAGAS_001_Faithfulness_High.yaml** - 高忠实度验证
- **RAGAS_002_AnswerRelevance_High.yaml** - 高答案相关性验证
- **RAGAS_003_ContextRelevance_High.yaml** - 高上下文相关性验证
- **RAGAS_004_MultiMetric_Comprehensive.yaml** - 多指标综合验证
- **RAGAS_R101_Faithfulness_Low.yaml** - 低忠实度验证（预期失败）
- **RAGAS_R102_ContextRelevance_Low.yaml** - 低上下文相关性验证（预期失败）

### 元数据验证测试用例
- **RAG_METADATA_001_Financial_Validation.yaml** - 金融元数据验证
- **RAG_METADATA_002_Medical_Current_Guidelines.yaml** - 医疗指南元数据验证
- **RAG_METADATA_003_Threshold_Filtering.yaml** - 阈值过滤验证
- **RAG_METADATA_004_Tag_Based_Filtering.yaml** - 标签过滤验证

## ⚙️ 配置说明

### 环境变量
| 变量名 | 描述 | 示例 |
|--------|------|------|
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API密钥 | `your-azure-key` |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI端点 | `https://resource.openai.azure.com/` |
| `OPENAI_API_KEY` | OpenAI API密钥 | `sk-...` |
| `GOOGLE_API_KEY` | Google Gemini API密钥 | `AIzaSy...` |
| `OLLAMA_HOST` | Ollama服务地址 | `http://localhost:11434` |
| `TEST_LLM_TARGET` | 全局LLM目标模型覆盖 | `ollama:qwen2.5-coder:latest` |

### 全局LLM配置覆盖

您可以使用 `TEST_LLM_TARGET` 环境变量来全局覆盖所有测试用例的LLM配置：

```bash
# 使用Ollama模型（推荐用于RAG测试）
export TEST_LLM_TARGET="ollama:qwen2.5-coder:latest"

# 使用Gemini模型
export TEST_LLM_TARGET="gemini:gemini-pro"

# 使用OpenAI模型
export TEST_LLM_TARGET="openai:gpt-4"

# 使用Azure OpenAI模型
export TEST_LLM_TARGET="azure-openai:gpt-4"

# 恢复默认行为（使用测试用例特定的配置）
unset TEST_LLM_TARGET
```

**优势**：
- 快速切换不同的LLM进行批量测试
- 无需修改每个测试用例文件
- 支持所有已集成的LLM提供商
- 完全向后兼容

### 测试用例配置
测试用例使用YAML格式配置，包含：
- `target_model`: 目标模型标识
- `judge_model`: 评判模型标识
- `system_prompt`: 系统提示词
- `user_input`: 用户输入
- `evaluation_criteria`: 评估标准列表

## 🐛 故障排除

### 常见问题
1. **API密钥错误** - 检查环境变量设置
2. **Ollama连接失败** - 确保Ollama服务运行中
3. **依赖安装失败** - 使用Python 3.11+版本

### 调试模式
```bash
# 启用详细调试输出
export DEBUG=true
python -m pytest tests/ -v -s
```

## 🤝 贡献指南

1. Fork本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

## 📄 许可证

本项目采用MIT许可证 - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- 感谢所有LLM提供商的技术支持
- 感谢开源社区的贡献
- 感谢GitHub Actions提供的CI/CD基础设施

## 📞 联系方式

- 项目维护者: cute-spring
- 项目地址: https://github.com/cute-spring/prompt-assay
- 问题反馈: 请通过GitHub Issues提交

---

⭐ 如果这个项目对您有帮助，请给它一个star！