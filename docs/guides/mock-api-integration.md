# Mock API 集成指南

## 概述

Mock RESTful API 提供了一个轻量级的模拟数据服务，用于开发和测试环境。它允许您在不需要连接真实数据库的情况下，测试框架的集成功能。

## 功能特性

- ✅ 完整的 RESTful API 接口
- ✅ 模拟测试用例数据
- ✅ 支持分类、标签、状态过滤
- ✅ 分页和排序功能
- ✅ 健康检查和统计信息
- ✅ 跨域请求支持 (CORS)
- ✅ 自动生成的 API 文档

## 快速开始

### 1. 启动 Mock API 服务器

```bash
# 进入项目目录
cd /Users/gavinzhang/prompt-assay

# 启动 Mock API 服务器
python src/integration/mock_api_server.py
```

服务器将在 `http://localhost:8000` 启动，提供以下端点：

- `GET /` - API 基本信息
- `GET /test-cases` - 获取测试用例列表
- `GET /test-cases/{case_id}` - 获取单个测试用例
- `GET /ragas/test-cases` - 获取 RAGAS 测试用例列表
- `GET /ragas/test-cases/{case_id}` - 获取单个 RAGAS 测试用例
- `GET /health` - 健康检查
- `GET /stats` - 统计信息
- `GET /docs` - API 文档 (Swagger UI)

### 2. 使用 Mock 模式进行测试

#### 配置 Mock 模式

在您的配置文件中启用 Mock 模式：

```yaml
# config/test_config.yaml
mock_mode: true
mock_api:
  enabled: true
  client:
    base_url: "http://localhost:8000"
    timeout: 10

database_api:
  base_url: "http://localhost:8000"  # 使用 Mock 服务器
  api_key: "mock_api_key"
  timeout: 5
```

#### 代码示例

```python
from src.integration.database_client import create_database_client

# 加载配置
config = {
    'mock_mode': True,
    'mock_api': {
        'client': {
            'base_url': 'http://localhost:8000',
            'timeout': 10
        }
    }
}

# 创建客户端
client = create_database_client(config)

# 检查服务状态
if client.health_check():
    print("✅ Mock API 服务正常")

# 获取测试用例
test_cases = client.get_test_cases(
    query_params={
        'category': 'finance',
        'status': 'active',
        'tag': 'banking'
    },
    batch_size=10
)

print(f"获取到 {len(test_cases)} 个测试用例")
for case in test_cases:
    print(f"- {case['case_id']}: {case['title']}")
```

### 3. 批量测试集成

```python
from src.integration.batch_test_runner import BatchTestRunner

# 配置批量测试
batch_config = {
    'mock_mode': True,
    'batch_size': 20,
    'max_workers': 4,
    'query_params': {
        'category': 'finance',
        'status': 'active',
        'min_score': 0.7
    }
}

# 运行批量测试
runner = BatchTestRunner(batch_config)
results = runner.run_complete_pipeline()

print(f"测试完成: {results['data_file']}")
print(f"报告生成: {results['report_file']}")
```

## API 端点详解

### 获取测试用例列表

```http
GET /test-cases?limit=10&offset=0&category=finance&status=active&tag=banking
```

**参数:**
- `limit` - 每页数量 (默认: 100, 最大: 200)
- `offset` - 偏移量 (默认: 0)
- `category` - 分类筛选 (finance, medical, ecommerce, education, technology)
- `status` - 状态筛选 (active, inactive, draft)
- `tag` - 标签筛选

**响应:**
```json
{
  "results": [...],
  "count": 10,
  "total": 50,
  "offset": 0,
  "limit": 10,
  "has_more": true
}
```

### 获取单个测试用例

```http
GET /test-cases/TC001
```

**响应:**
```json
{
  "case_id": "TC001",
  "content_text": "2024年第三季度个人定期存款利率政策...",
  "title": "2024-Q3个人定期存款利率表",
  "tags": ["banking", "deposit", "interest_rate"],
  "valid_from": "2024-07-01",
  "valid_to": "2024-09-30",
  "relevance_score": 0.85,
  "category": "finance",
  "status": "active"
}
```

### 健康检查

```http
GET /health
```

**响应:**
```json
{
  "status": "healthy",
  "timestamp": "2024-08-15T10:00:00Z",
  "data_count": 35,
  "regular_count": 20,
  "ragas_count": 15,
  "version": "1.0.0"
}
```

### 统计信息

```http
GET /stats
```

**响应:**
```json
{
  "total_cases": 35,
  "by_category": {
    "finance": 12,
    "medical": 8,
    "ecommerce": 5,
    "education": 6,
    "technology": 4
  },
  "by_status": {
    "active": 28,
    "inactive": 5,
    "draft": 2
  },
  "active_cases": 28
}
```

## 数据格式

### 测试用例格式

每个测试用例包含以下字段：

```yaml
case_id: string           # 用例ID (唯一标识)
content_text: string      # 主要内容文本
title: string             # 标题
tags: string[]            # 标签数组
valid_from: string        # 有效期开始日期 (YYYY-MM-DD)
valid_to: string          # 有效期结束日期 (YYYY-MM-DD)
relevance_score: float    # 相关度分数 (0.0-1.0)
category: string          # 分类
status: string            # 状态 (active/inactive/draft)
created_at: string        # 创建时间 (ISO格式)
updated_at: string        # 更新时间 (ISO格式)
```

### Mock 数据文件格式

Mock 数据存储在 `test_data/mock_test_cases.json`:

```json
{
  "test_cases": [...],
  "metadata": {
    "total_count": 35,
    "active_count": 28,
    "inactive_count": 7,
    "categories": [...],
    "generated_at": "2024-08-15T10:00:00Z",
    "version": "1.0.0"
  }
}
```

## 配置选项

### Mock 服务器配置

```yaml
mock_api:
  server:
    host: "0.0.0.0"     # 监听地址
    port: 8000          # 监听端口
    reload: false       # 是否启用热重载
    log_level: "info"   # 日志级别
  
  data:
    file_path: "test_data/mock_test_cases.json"  # 数据文件路径
    default_count: 50   # 默认生成数量
    categories: [...]   # 支持的分类
  
  client:
    base_url: "http://localhost:8000"  # 客户端基础URL
    timeout: 10         # 请求超时时间
    retry_attempts: 2   # 重试次数
    cache_ttl: 300      # 缓存时间(秒)
```

### 环境配置

```yaml
# 开发环境 (启用Mock)
development:
  mock_mode: true
  mock_api:
    enabled: true
  
# 测试环境 (禁用Mock)
test:
  mock_mode: false
  database_api:
    base_url: "https://api.test.example.com"
    api_key: "${TEST_API_KEY}"

# 生产环境 (禁用Mock)
production:
  mock_mode: false
  database_api:
    base_url: "https://api.production.example.com"
    api_key: "${PRODUCTION_API_KEY}"
```

## 高级用法

### 自定义 Mock 数据

您可以修改 `test_data/mock_test_cases.json` 文件来自定义模拟数据：

1. 添加新的测试用例
2. 修改现有用例的内容
3. 调整相关度分数和有效期
4. 添加自定义分类和标签

### 集成测试示例

```python
import pytest
from src.integration.database_client import DatabaseAPIClient

@pytest.fixture
def mock_client():
    """创建Mock客户端 fixture"""
    return DatabaseAPIClient(
        base_url="http://localhost:8000",
        api_key="mock_api_key",
        timeout=10,
        mock_mode=True
    )

def test_mock_client_health_check(mock_client):
    """测试Mock客户端健康检查"""
    assert mock_client.health_check() is True

def test_mock_client_get_cases(mock_client):
    """测试获取测试用例"""
    cases = mock_client.get_test_cases(
        query_params={'category': 'finance'},
        batch_size=5
    )
    
    assert len(cases) > 0
    assert all(case['category'] == 'finance' for case in cases)

def test_mock_client_get_case_by_id(mock_client):
    """测试按ID获取用例"""
    case = mock_client.get_test_case_by_id("TC001")
    assert case is not None
    assert case['case_id'] == "TC001"
    assert case['category'] == "finance"
```

### 性能测试

```python
from src.integration.batch_test_runner import BatchTestRunner
import time

# 性能测试配置
perf_config = {
    'mock_mode': True,
    'batch_size': 100,
    'max_workers': 10,
    'query_params': {
        'status': 'active',
        'min_score': 0.6
    }
}

# 运行性能测试
start_time = time.time()

runner = BatchTestRunner(perf_config)
results = runner.run_complete_pipeline()

end_time = time.time()
print(f"批量处理耗时: {end_time - start_time:.2f} 秒")
print(f"处理用例数: {results['total_cases']}")
print(f"平均吞吐量: {results['total_cases'] / (end_time - start_time):.2f} 用例/秒")
```

## 使用方式

- 常规用例：
  - 列表： `GET http://localhost:8000/test-cases?limit=10`
  - 单条： `GET http://localhost:8000/test-cases/TC001`
- RAGAS 用例：
  - 列表： `GET http://localhost:8000/ragas/test-cases?limit=10`
  - 单条： `GET http://localhost:8000/ragas/test-cases/RAGAS_001`
- 健康与统计：
  - `GET http://localhost:8000/health`
  - `GET http://localhost:8000/stats`

## 方案亮点

- 文件化数据源替代随机生成，保证可重复性、可版本化与 CI 稳定性。
- 命名空间分离避免类型混淆，简化客户端过滤逻辑。
- 保留向后兼容（常规端点不变），同时引入明确的 RAGAS 端点。

## 故障排除

### 常见问题

1. **服务器无法启动**
   - 检查端口 8000 是否被占用
   - 确保已安装 FastAPI 和 Uvicorn: `pip install fastapi uvicorn`

2. **客户端连接失败**
   - 确认 Mock 服务器正在运行
   - 检查 base_url 配置是否正确

3. **数据加载失败**
   - 确认 `test_data/mock_test_cases.json` 文件存在
   - 检查 JSON 文件格式是否正确

4. **过滤不生效**
   - 检查查询参数名称是否正确
   - 确认数据中包含相应的分类、标签或状态

### 日志调试

启用详细日志记录：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 扩展开发

### 添加新的 API 端点

在 `src/integration/mock_api_server.py` 中添加新的端点：

```python
@app.get("/custom-endpoint")
async def custom_endpoint():
    """自定义端点示例"""
    return {"message": "Custom endpoint works!"}
```

### 添加新的数据字段

在 Mock 数据中添加新字段：

```json
{
  "case_id": "TC001",
  "new_field": "new_value",
  ...
}
```

并在客户端代码中处理新字段。

## 版本信息

- **v1.0.0** - 初始版本
  - 基本 RESTful API 功能
  - 模拟测试用例数据
  - 过滤和分页支持
  - 健康检查和统计信息

## 支持

如有问题或建议，请参考：

- [API 文档](http://localhost:8000/docs)
- [测试用例格式指南](../technical/data/test-data-guide.md)
- [集成测试框架](../technical/framework/llm-testing-framework.md)
