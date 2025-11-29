# 📚 文档索引 - LLM测试框架

## 概述
本文档是LLM测试框架的完整文档索引，帮助您快速找到所需的文档资源。

## 🗂️ 文档分类索引

### 1. 🚀 快速入门

| 文档名称 | 文件路径 | 主要作用 | 目标用户 |
|---------|---------|---------|---------|
| **5分钟快速入门** | `guides/quickstart.md` | 最快速的安装和运行指南 | 新用户、初学者 |
| 主README | `/README.md` | 项目总体介绍和功能特性 | 所有用户 |

### 2. 📖 使用指南

| 文档名称 | 文件路径 | 主要作用 | 目标用户 |
|---------|---------|---------|---------|
| **API密钥管理** | `guides/api-keys.md` | API密钥安全最佳实践 | 开发者、运维 |
| **环境变量配置** | `guides/environments.md` | 环境变量管理指南 | 开发者、运维 |
| **多提供商配置** | `guides/multi-provider.md` | 多LLM提供商配置指南 | 开发者 |
| **测试用例模板** | `guides/test-case-template.md` | 测试用例编写详细说明 | 测试工程师、开发者 |
| **故障排除手册** | `guides/troubleshooting.md` | 常见问题诊断和解决方案 | 所有用户 |

### 3. 🔧 技术文档

| 文档名称 | 文件路径 | 主要作用 | 目标用户 |
|---------|---------|---------|---------|
| **框架架构设计** | `technical/framework/llm-testing-framework.md` | 技术实现方案和架构设计 | 架构师、开发者 |
| **RAGAS集成指南** | `technical/rag/evaluation/ragas-integration.md` | RAGAS轻量级集成方案 | 开发者、研究员 |
| **金融监管合规** | `technical/compliance/financial-regulations.md` | 金融领域合规要求 | 金融行业用户 |
| **测试数据指南** | `technical/data/test-data-guide.md` | 测试数据管理和使用指南 | 测试工程师 |

### 4. 📊 报告和进度

| 文档名称 | 文件路径 | 主要作用 | 目标用户 |
|---------|---------|---------|---------|
| 项目进度报告 | `reports/progress/project-progress-report.md` | 项目开发进度和里程碑 | 项目经理、利益相关者 |
| RAGAS测试计划 | `test-cases/rag/evaluation/ragas-test-plan.md` | RAGAS评估测试计划 | 测试负责人 |

### 5. 🧪 测试用例文档

| 文档名称 | 文件路径 | 主要作用 | 目标用户 |
|---------|---------|---------|---------|
| RAG查询重写概述 | `technical/rag/query-rewrite/overview.md` | RQR功能总体介绍 | 所有用户 |
| RQR实现计划 | `technical/rag/query-rewrite/implementation-plan.md` | RQR功能开发计划 | 开发者、项目经理 |
| RQR测试规范 | `technical/rag/query-rewrite/test-case-specification.md` | RQR测试用例规范 | 测试工程师 |
| 金融领域测试 | `technical/rag/query-rewrite/financial-domain.md` | 金融领域特定要求 | 金融行业用户 |

## 🎯 文档使用场景

### 根据角色选择文档

#### 👨‍💻 **开发者**
1. 开始使用 → `guides/quickstart.md`
2. 环境配置 → `guides/environments.md`
3. API集成 → `guides/multi-provider.md`
4. 技术实现 → `technical/framework/llm-testing-framework.md`

#### 🧪 **测试工程师**
1. 编写测试用例 → `guides/test-case-template.md`
2. RAGAS评估 → `technical/rag/evaluation/ragas-integration.md`
3. 测试数据管理 → `technical/data/test-data-guide.md`
4. 问题诊断 → `guides/troubleshooting.md`

#### 👔 **项目经理**
1. 项目概览 → `/README.md`
2. 进度跟踪 → `reports/progress/project-progress-report.md`
3. 功能规划 → `technical/rag/query-rewrite/implementation-plan.md`

#### 🏦 **金融行业用户**
1. 合规要求 → `technical/compliance/financial-regulations.md`
2. 领域测试 → `technical/rag/query-rewrite/financial-domain.md`
3. 风险提示 → 查看具体测试用例中的监管要求

## 📖 阅读顺序建议

### 新手入门路径
1. **第一站**: `guides/quickstart.md` (5分钟快速开始)
2. **第二站**: `/README.md` (了解项目全貌)
3. **第三站**: `guides/test-case-template.md` (学习编写测试用例)
4. **第四站**: `guides/troubleshooting.md` (掌握问题解决方法)

### 开发者深入路径
1. **基础**: `guides/quickstart.md` + `guides/environments.md`
2. **进阶**: `technical/framework/llm-testing-framework.md`
3. **专业**: `technical/rag/evaluation/ragas-integration.md`
4. **专家**: 各技术领域的详细文档

## 🔄 文档更新状态

| 文档类型 | 更新频率 | 最后检查 | 状态 |
|---------|---------|---------|------|
| 快速入门指南 | 高 | 2024-12-29 | ✅ 最新 |
| 使用指南 | 中 | 2024-12-29 | ✅ 最新 |
| 技术文档 | 低 | 2024-12-29 | ✅ 最新 |
| 测试用例 | 中 | 2024-12-29 | ✅ 最新 |

## 🆘 获取帮助

### 问题诊断流程
1. 首先查看 → `guides/troubleshooting.md`
2. 搜索相关 → 技术文档中的具体主题
3. 检查 → 测试用例中的配置示例
4. 查阅 → API密钥和环境变量配置指南

### 文档贡献
欢迎对文档进行改进和补充！请：
1. 遵循现有的文档结构和格式
2. 保持语言简洁明了
3. 提供实际的代码示例
4. 包含相关的使用场景

## 📞 支持资源

- **问题反馈**: 查看具体文档中的问题上报流程
- **功能请求**: 参考技术文档中的实现计划
- **漏洞报告**: 遵循安全最佳实践指南
- **社区支持**: 查看项目社区指南（待补充）

---

💡 **提示**: 将此文档作为您的导航地图，根据需要快速跳转到相关文档部分。所有文档都支持搜索功能，可以使用 `Ctrl+F` 快速查找关键词。