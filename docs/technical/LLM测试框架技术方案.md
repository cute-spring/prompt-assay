# LLM测试框架 - 测试策略与技术实现方案

## 1. 概述

### 1.1 项目背景
本测试框架旨在为大型语言模型(LLM)应用提供全面的自动化测试解决方案，支持多种评估标准和测试场景，确保LLM输出的质量、准确性和可靠性。

### 1.2 核心目标
- ✅ 支持多种LLM评估标准
- ✅ 提供可配置的测试用例管理
- ✅ 支持真实LLM模型和Mock测试
- ✅ 生成详细的测试报告
- ✅ 易于扩展和维护

### 1.3 技术栈
- **编程语言**: Python 3.11+
- **测试框架**: Pytest
- **LLM集成**: Ollama API, Google Generative AI, Azure OpenAI API, OpenAI API
- **报告生成**: pytest-html, 自定义HTML报告
- **配置文件**: YAML
- **依赖管理**: pip + requirements.txt

## 2. 测试策略

### 2.1 测试层级架构

#### 2.1.1 单元测试层
```
└── tests/
    ├── test_llm_evaluations.py    # 核心测试逻辑
    └── conftest.py               # 测试配置和fixture
```

#### 2.1.2 测试用例层
```
└── test_cases/
    ├── TC001_Keyword_Check.yaml
    ├── TC002_Semantic_Similarity.yaml
    ├── TC003_Complex_JSON_Analysis.yaml
    ├── TC005_Style_Check.yaml
    ├── TC006_Comprehensive_Evaluation.yaml
    ├── TC008_Fact_Accuracy_Check.yaml
    ├── TC009_Consistency_Check.yaml
    ├── TC011_Keyword_Check_Failed.yaml
    ├── TC012_Semantic_Similarity_Failed.yaml
    ├── TC013_Grounding_Check_Failed.yaml
    ├── TC014_Style_Check_Failed.yaml
    ├── TC015_Azure_OpenAI_Test.yaml
    └── TC016_OpenAI_Test.yaml
```

#### 2.1.3 数据层
```
└── test_data/
    ├── ecommerce_products.json
    └── market_analysis_context.json
```

### 2.2 测试类型

#### 2.2.1 功能测试
- **关键词检查**: 验证输出包含必需关键词，不包含禁止关键词
- **语义相似度**: 基于嵌入向量的余弦相似度计算
- **事实准确性**: 验证输出基于上下文事实
- **风格检查**: 确保输出符合指定的写作风格
- **一致性检查**: 检测文本内部矛盾和信息不一致

#### 2.2.2 集成测试
- LLM API集成测试
- 嵌入模型集成测试
- 配置管理系统测试

#### 2.2.3 性能测试
- 响应时间监控
- 并发处理能力
- 资源使用情况

#### 2.2.4 负面测试
- 故意设计失败的测试用例
- 错误处理验证
- 边界条件测试

### 2.3 测试用例设计原则

#### 2.3.1 成功测试用例
- **TC001_Keyword_Check.yaml**: 关键词匹配验证
- **TC002_Semantic_Similarity.yaml**: 语义相似度验证
- **TC003_Complex_JSON_Analysis.yaml**: 复杂JSON分析验证
- **TC005_Style_Check.yaml**: 写作风格验证
- **TC006_Comprehensive_Evaluation.yaml**: 综合评估验证
- **TC008_Fact_Accuracy_Check.yaml**: 事实准确性验证
- **TC009_Consistency_Check.yaml**: 一致性验证

#### 2.3.2 特意设计的失败测试用例
- **TC011_Keyword_Check_Failed.yaml**: 关键词缺失验证（特意设计为失败）
- **TC012_Semantic_Similarity_Failed.yaml**: 低相似度验证（特意设计为失败）
- **TC013_Grounding_Check_Failed.yaml**: 虚构信息验证（特意设计为失败）
- **TC014_Style_Check_Failed.yaml**: 不专业语言验证（特意设计为失败）

#### 2.3.3 新LLM提供商测试用例
- **TC015_Azure_OpenAI_Test.yaml**: Azure OpenAI集成验证
- **TC016_OpenAI_Test.yaml**: OpenAI集成验证

### 2.3 测试数据策略

#### 2.3.1 测试数据管理
- 使用JSON文件存储测试上下文数据
- YAML配置文件定义测试用例规范
- 支持绝对路径和相对路径引用

#### 2.3.2 数据驱动测试
```python
@pytest.mark.parametrize("case_path", load_test_cases())
def test_llm_response(case_path, test_utils):
    # 数据驱动测试逻辑
```

### 2.4 测试环境策略

#### 2.4.1 环境配置
- **开发环境**: 本地Ollama + Mock客户端
- **测试环境**: 真实Ollama模型
- **生产环境**: 云LLM服务集成

#### 2.4.2 环境检测
```python
try:
    response = requests.get("http://localhost:11434/api/tags", timeout=5)
    response.raise_for_status()
    return OllamaClient(model="qwen3:0.6b", embedding_model="nomic-embed-text:latest")
except:
    return MockLLMClient()
```

## 3. 技术实现方案

### 3.1 架构设计

#### 3.1.1 核心组件
```
src/framework/
└── utils.py
    ├── LLMClient (抽象基类)
    ├── OllamaClient (Ollama集成)
    ├── GoogleGenAIClient (Google AI集成)
    ├── AzureOpenAIClient (Azure OpenAI集成)
    ├── OpenAIClient (OpenAI集成)
    ├── MockLLMClient (模拟客户端)
    └── TestUtils (测试工具类)
```

#### 3.1.2 类关系图
```
+----------------+      +-----------------+      +-----------------+
|   TestUtils    |◆---->|   LLMClient     |<|----|   OllamaClient  |
+----------------+      +-----------------+      +-----------------+
       |                         |----| GoogleGenAIClient
       |                         |----| AzureOpenAIClient
       |                         |----| OpenAIClient
       |                         |----| MockLLMClient
       |
+----------------+
| Test Cases     |
+----------------+
```

### 3.2 核心实现细节

#### 3.2.1 LLMClient 抽象类
```python
class LLMClient(ABC):
    @abstractmethod
    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        """生成JSON格式的LLM响应"""
        
    @abstractmethod 
    def ask_binary_question(self, question: str, reference: str) -> bool:
        """回答二元问题（是/否）"""
        
    @abstractmethod
    def embed(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
```

#### 3.2.2 LLM客户端实现

##### 3.2.2.1 OllamaClient
```python
class OllamaClient(LLMClient):
    def __init__(self, model: str, embedding_model: str | None = None):
        self.model = model
        self.embedding_model = embedding_model
        self.base_url = "http://localhost:11434"
```

##### 3.2.2.2 GoogleGeminiClient
```python
class GoogleGeminiClient(LLMClient):
    def __init__(self, model: str, embedding_model: str | None = None, 
                 api_key: str | None = None):
        self.model = model
        self.embedding_model = embedding_model
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("Google API key is required")
```

##### 3.2.2.3 AzureOpenAIClient
```python
class AzureOpenAIClient(LLMClient):
    def __init__(self, model: str, embedding_model: str | None = None,
                 api_key: str | None = None, endpoint: str | None = None,
                 api_version: str = "2024-02-15-preview"):
        self.model = model
        self.embedding_model = embedding_model
        self.api_key = api_key or os.getenv("AZURE_OPENAI_API_KEY")
        self.endpoint = endpoint or os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_version = api_version
        if not self.api_key:
            raise ValueError("Azure OpenAI API key is required")
        if not self.endpoint:
            raise ValueError("Azure OpenAI endpoint is required")
```

##### 3.2.2.4 OpenAIClient
```python
class OpenAIClient(LLMClient):
    def __init__(self, model: str, embedding_model: str | None = None,
                 api_key: str | None = None, base_url: str | None = None):
        self.model = model
        self.embedding_model = embedding_model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or "https://api.openai.com/v1"
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
```

#### 3.2.3 AzureOpenAIClient 实现
```python
class AzureOpenAIClient(LLMClient):
    def __init__(self, model: str, embedding_model: str | None = None, 
                 api_key: str | None = None, endpoint: str | None = None,
                 api_version: str = "2024-02-15-preview") -> None:
        """
        Azure OpenAI客户端
        
        Args:
            model: 模型名称，如"gpt-4.1"或"gpt-5"
            embedding_model: 嵌入模型名称，如"text-embedding-ada-002"
            api_key: Azure OpenAI API密钥
            endpoint: Azure OpenAI终结点URL
            api_version: API版本
        """
        self.model = model
        self.embedding_model = embedding_model
        self.api_key = api_key or os.getenv("AZURE_OPENAI_API_KEY")
        self.endpoint = endpoint or os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_version = api_version
        
        if not self.api_key:
            raise ValueError("Azure OpenAI API key is required")
        if not self.endpoint:
            raise ValueError("Azure OpenAI endpoint is required")
        
        # 确保endpoint以斜杠结尾
        self.endpoint = self.endpoint.rstrip("/") + "/"

    def embed(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        if not self.embedding_model:
            raise ValueError("Embedding model is required for Azure OpenAI embeddings")
        
        url = f"{self.endpoint}openai/deployments/{self.embedding_model}/embeddings"
        
        headers = {
            "Content-Type": "application/json",
            "api-key": self.api_key
        }
        
        payload = {
            "input": text,
            "encoding_format": "float"
        }
        
        params = {"api-version": self.api_version}
        
        try:
            response = requests.post(url, headers=headers, json=payload, params=params, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            # 返回嵌入向量
            return result["data"][0]["embedding"]
            
        except requests.RequestException as e:
            raise RuntimeError(f"Azure OpenAI Embedding API请求失败: {e}")
```

#### 3.2.4 OpenAIClient 实现
```python
class OpenAIClient(LLMClient):
    def __init__(self, model: str, embedding_model: str | None = None, 
                 api_key: str | None = None, base_url: str | None = None) -> None:
        """
        OpenAI客户端
        
        Args:
            model: 模型名称，如"gpt-4-turbo"
            embedding_model: 嵌入模型名称，如"text-embedding-3-small"
            api_key: OpenAI API密钥
            base_url: OpenAI API基础URL（可选，用于自定义端点）
        """
        self.model = model
        self.embedding_model = embedding_model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or "https://api.openai.com/v1"
        
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        # 确保base_url以斜杠结尾
        self.base_url = self.base_url.rstrip("/") + "/"

    def embed(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        if not self.embedding_model:
            raise ValueError("Embedding model is required for OpenAI embeddings")
        
        url = f"{self.base_url}embeddings"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.embedding_model,
            "input": text,
            "encoding_format": "float"
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            # 返回嵌入向量
            return result["data"][0]["embedding"]
            
        except requests.RequestException as e:
            raise RuntimeError(f"OpenAI Embedding API请求失败: {e}")
```

#### 3.2.3 TestUtils 测试工具类
```python
class TestUtils:
    def __init__(self, llm_as_judge_client: LLMClient):
        self.llm_as_judge_client = llm_as_judge_client
    
    def assert_keyword_check(self, text: str, must_include: List[str], 
                           must_exclude: List[str]) -> None:
        """关键词检查断言"""
        
    def assert_semantic_similarity(self, text: str, expected_answer: str, 
                                threshold: float) -> None:
        """语义相似度断言"""
        
    def assert_style(self, text: str, must_be: List[str] | None = None, 
                   must_not_be: List[str] | None = None) -> None:
        """风格检查断言"""
        
    def assert_fact_accuracy(self, text: str, context: str, 
                           max_errors: int = 1) -> None:
        """事实准确性断言"""
        
    def assert_consistency(self, text: str, fields: List[str] = None) -> None:
        """一致性检查断言"""
```

### 3.3 测试用例配置格式

#### 3.3.1 YAML配置文件结构
```yaml
test_id: TC001
description: 电商产品关键词检查
target_model: "ollama:qwen3:0.6b"
judge_model: "ollama:qwen3:0.6b"
embedding_model: "ollama:nomic-embed-text:latest"
context_data_file: "test_data/ecommerce_products.json"
checks:
  - type: "keyword_check"
    field: "summary_markdown"
    must_include: ["影像", "电池", "优势"]
    must_exclude: ["缺点", "不足"]
```

#### 3.3.2 支持的检查类型
```yaml
# 语义相似度检查
- type: "semantic_similarity"
  field: "market_analysis"
  expected_answer: "智能手机市场在2023年呈现稳定增长"
  threshold: 0.6

# 事实准确性检查  
- type: "fact_accuracy_check"
  field: "financial_analysis"
  max_errors: 1

# 风格检查
- type: "style_check"
  field: "product_description"
  must_be: ["formal", "professional"]
  must_not_be: ["informal", "casual"]

# 一致性检查
- type: "consistency_check"
  field: "technical_specs"
  fields: ["processor", "memory", "storage"]
```

### 3.4 测试执行流程

#### 3.4.1 测试执行序列图
```
+----------+     +-----------+     +-------------+     +-----------+
| Pytest   |     | Test Case |     | TestUtils   |     | LLMClient |
+----------+     +-----------+     +-------------+     +-----------+
     |                |                 |                 |
     | load_test_case |                 |                 |
     |--------------->|                 |                 |
     |                |                 |                 |
     |                | parse YAML      |                 |
     |                |--------------->|                 |
     |                |                 |                 |
     |                | execute checks  |                 |
     |                |--------------->|                 |
     |                |                 | call LLM API    |
     |                |                 |--------------->|
     |                |                 |                 |
     |                |                 | process response|
     |                |                 |<---------------|
     |                |                 |                 |
     |                | assert results  |                 |
     |                |<---------------|                 |
     |                |                 |                 |
     | generate report|                 |                 |
     |<---------------|                 |                 |
```

#### 3.4.2 具体执行步骤
1. **加载测试用例**: 从YAML文件加载测试规范
2. **准备测试数据**: 加载相关的上下文数据文件
3. **调用目标模型**: 使用target_model生成LLM响应
4. **执行检查**: 对LLM输出执行所有配置的检查
5. **生成报告**: 收集测试结果并生成HTML报告

### 3.5 错误处理和恢复

#### 3.5.1 异常处理策略
```python
try:
    # LLM API调用
    response = self.llm_client.generate_response(prompt)
except requests.RequestException as e:
    # 网络错误处理
    logger.error(f"LLM API请求失败: {e}")
    raise LLMConnectionError(f"无法连接LLM服务: {e}")
except json.JSONDecodeError as e:
    # JSON解析错误处理
    logger.error(f"LLM响应JSON解析失败: {e}")
    raise LLMResponseError(f"无效的LLM响应格式: {e}")
except Exception as e:
    # 其他未知错误
    logger.error(f"未知错误: {e}")
    raise LLMError(f"LLM处理失败: {e}")
```

#### 3.5.2 重试机制
```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def call_llm_with_retry(self, prompt: str):
    """带重试机制的LLM调用"""
    return self.llm_client.generate_response(prompt)
```

## 4. 部署和运维

### 4.1 环境要求

#### 4.1.1 系统要求
- Python 3.11+
- Ollama (可选，用于本地LLM测试)
- Google Cloud账户 (可选，用于Gemini API)

#### 4.1.2 依赖安装
```bash
pip install -r requirements.txt
# 主要依赖:
# pytest>=7.0.0
# pytest-html>=4.0.0
# pytest-metadata>=3.0.0
# requests>=2.31.0
# PyYAML>=6.0.0
# google-generativeai>=0.3.0 (可选)
# openai>=1.0.0 (可选，用于OpenAI和Azure OpenAI集成)
```

### 4.2 配置管理

#### 4.2.1#### 4.2.2 环境变量配置
```bash
export GOOGLE_API_KEY="your-google-api-key"
export AZURE_OPENAI_API_KEY="your-azure-openai-api-key"
export AZURE_OPENAI_ENDPOINT="your-azure-openai-endpoint"
export OPENAI_API_KEY="your-openai-api-key"
export OLLAMA_HOST="http://localhost:11434"
export TEST_ENV="production"  # development, testing, production
```

### 4.3 环境变量配置表

| 环境变量 | 描述 | 示例值 |
|---------|------|--------|
| `GOOGLE_API_KEY` | Google Gemini API密钥 | `AIzaSy...` |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API密钥 | `your-azure-key` |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI服务端点 | `https://your-resource.openai.azure.com/` |
| `OPENAI_API_KEY` | OpenAI API密钥 | `sk-...` |
| `OLLAMA_HOST` | Ollama服务地址 | `http://localhost:11434` |
| `TEST_ENV` | 测试环境类型 | `production` | 配置文件
```ini# pytest.ini
[pytest]
addopts = -v --html=report.html --self-contained-html
python_files = test_*.py
python_classes = Test*
python_functions = test_*
```

### 4.3 持续集成

#### 4.3.1 GitHub Actions配置
```yaml
name: LLM Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      ollama:
        image: ollama/ollama:latest
        ports:
          - 11434:11434
    
    steps:
    - uses: actions/checkout@v4
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: pip install -r requirements.txt
    
    - name: Wait for Ollama
      run: sleep 30
    
    - name: Pull Ollama model
      run: ollama pull qwen3:0.6b && ollama pull nomic-embed-text:latest
    
    - name: Run tests
      run: python -m pytest tests/ -v --html=report.html
    
    - name: Upload test report
      uses: actions/upload-artifact@v3
      with:
        name: test-report
        path: report.html
```

## 5. 扩展和定制

### 5.1 添加新的检查类型

#### 5.1.1 实现新的检查器
```python
def assert_toxicity_check(self, text: str, threshold: float = 0.7) -> None:
    """毒性内容检查"""
    if hasattr(self.llm_as_judge_client, "classify_toxicity"):
        toxicity_score = self.llm_as_judge_client.classify_toxicity(text)
        if toxicity_score > threshold:
            raise AssertionError(f"毒性内容得分 {toxicity_score:.3f} 超过阈值 {threshold:.3f}")
    else:
        # 回退到关键词检查
        toxic_keywords = ["hate", "offensive", "abusive"]
        if any(keyword in text.lower() for keyword in toxic_keywords):
            raise AssertionError("检测到潜在毒性内容")
```

#### 5.1.2 注册新的检查类型
```yaml
checks:
  - type: "toxicity_check"
    field: "user_comment"
    threshold: 0.7
```

### 5.2 支持新的LLM提供商

#### 5.2.1 实现新的LLM客户端
```python
class OpenAIClient(LLMClient):
    def __init__(self, api_key: str, model: str = "gpt-4"):
        self.api_key = api_key
        self.model = model
        self.client = openai.OpenAI(api_key=api_key)
    
    def generate_json_response(self, prompt: str) -> Dict[str, Any]:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={ "type": "json_object" }
        )
        return json.loads(response.choices[0].message.content)
```

### 5.3 性能优化

#### 5.3.1 批量处理优化
```python
def batch_embed(self, texts: List[str]) -> List[List[float]]:
    """批量生成嵌入向量"""
    if hasattr(self.llm_client, "batch_embed"):
        return self.llm_client.batch_embed(texts)
    else:
        # 顺序处理回退
        return [self.llm_client.embed(text) for text in texts]
```

#### 5.3.2 缓存机制
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_embed(self, text: str) -> List[float]:
    """带缓存的嵌入生成"""
    return self.llm_client.embed(text)
```

## 6. 质量保证

### 6.1 代码质量

#### 6.1.1 静态代码分析
```bash
# 类型检查
mypy src/ tests/

# 代码风格检查  
flake8 src/ tests/

# 安全漏洞扫描
bandit -r src/
```

#### 6.1.2 测试覆盖率
```bash
# 生成测试覆盖率报告
pytest --cov=src --cov-report=html tests/

# 覆盖率要求
# 语句覆盖率 >= 85%
# 分支覆盖率 >= 80%
# 函数覆盖率 >= 90%
```

### 6.2 性能指标

#### 6.2.1 关键性能指标
- **响应时间**: < 30秒/测试用例
- **成功率**: > 95%
- **错误率**: < 2%
- **资源使用**: CPU < 70%, 内存 < 1GB

#### 6.2.2 监控和告警
```python
# 性能监控装饰器
def monitor_performance(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            end_time = time.time()
            
            # 记录性能指标
            duration = end_time - start_time
            if duration > 30:  # 超过30秒告警
                logger.warning(f"{func.__name__} 执行时间过长: {duration:.2f}s")
            
            return result
        except Exception as e:
            end_time = time.time()
            logger.error(f"{func.__name__} 执行失败: {e}")
            raise
    return wrapper
```

## 7. 附录

### 7.1 常用命令

#### 7.1.1 测试命令
```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试用例
pytest tests/test_llm_evaluations.py::test_llm_response -v

# 生成HTML报告
pytest tests/ -v --html=report.html --self-contained-html

# 带覆盖率报告
pytest tests/ --cov=src --cov-report=html
```

#### 7.1.2 开发命令
```bash
# 安装开发依赖
pip install -r requirements-dev.txt

# 代码格式化
black src/ tests/

# 导入排序
isort src/ tests/
```

### 7.2 故障排除

#### 7.2.1 常见问题
1. **Ollama连接失败**: 检查Ollama服务是否运行
2. **嵌入模型不支持**: 确认安装了nomic-embed-text模型
3. **JSON解析错误**: 检查LLM响应格式是否符合JSON规范
4. **超时错误**: 调整timeout参数或优化提示词

#### 7.2.2 调试技巧
```python
# 启用详细调试日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 检查嵌入向量维度
print(f"嵌入向量长度: {len(embeddings)}")
print(f"嵌入向量示例: {embeddings[:5]}")

# 验证语义相似度计算
print(f"相似度得分: {score:.3f}")
print(f"阈值: {threshold:.3f}")
```

---

**文档版本**: 1.0.0  
**最后更新**: 2025-11-27  
**维护者**: LLM测试框架团队