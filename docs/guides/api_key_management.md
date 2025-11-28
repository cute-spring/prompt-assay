# API密钥管理最佳实践

## 概述
本文档提供LLM测试框架中API密钥安全管理的全面指南，涵盖密钥生成、存储、轮换和监控的最佳实践。

## 安全原则

### 1. 最小权限原则
- 为不同用途创建不同的API密钥
- 限制每个密钥的权限范围
- 定期审查和撤销不必要的权限

### 2. 密钥分离
- 开发、测试、生产环境使用不同的密钥
- 不同LLM提供商使用独立的密钥
- 按功能模块分离密钥权限

### 3. 生命周期管理
- 设置密钥过期时间
- 实现自动轮换机制
- 建立密钥撤销流程

## 密钥类型和用途

### 1. 开发环境密钥
- **用途**: 本地开发和测试
- **权限**: 只读或有限写入权限
- **生命周期**: 短期（30-90天）

### 2. 测试环境密钥
- **用途**: CI/CD流水线和自动化测试
- **权限**: 特定模型的读写权限
- **生命周期**: 中期（90-180天）

### 3. 生产环境密钥
- **用途**: 生产环境服务
- **权限**: 最小必要权限
- **生命周期**: 长期（配合自动轮换）

## 密钥存储方案

### 1. 环境变量（基础方案）
```bash
# .env文件示例
OPENAI_API_KEY=sk-...
AZURE_OPENAI_API_KEY=...
```

**适用场景**: 本地开发、小型项目

### 2. 密钥管理服务（推荐方案）

#### AWS Secrets Manager
```python
import boto3
from botocore.exceptions import ClientError

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    try:
        response = client.get_secret_value(SecretId=secret_name)
        return response['SecretString']
    except ClientError as e:
        raise Exception(f"Error retrieving secret: {e}")
```

#### Azure Key Vault
```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

def get_azure_secret(vault_url, secret_name):
    credential = DefaultAzureCredential()
    client = SecretClient(vault_url=vault_url, credential=credential)
    secret = client.get_secret(secret_name)
    return secret.value
```

#### HashiCorp Vault
```python
import hvac

def get_vault_secret(vault_url, token, secret_path):
    client = hvac.Client(url=vault_url, token=token)
    secret = client.secrets.kv.read_secret_version(path=secret_path)
    return secret['data']['data']
```

### 3. 云提供商原生方案

#### Google Cloud Secret Manager
```python
from google.cloud import secretmanager

def access_secret_version(project_id, secret_id, version_id="latest"):
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"
    response = client.access_secret_version(name=name)
    return response.payload.data.decode("UTF-8")
```

## 密钥轮换策略

### 1. 自动轮换架构
```python
class KeyManager:
    def __init__(self):
        self.current_key = None
        self.next_key = None
        self.rotation_interval = 30 * 24 * 3600  # 30天
    
    def rotate_key(self):
        """执行密钥轮换"""
        if self.next_key:
            # 切换到新密钥
            self.current_key = self.next_key
            self.next_key = self.generate_new_key()
        else:
            # 初始化轮换
            self.current_key = self.get_current_key()
            self.next_key = self.generate_new_key()
```

### 2. 零停机轮换
1. **阶段1**: 生成新密钥并验证
2. **阶段2**: 并行使用新旧密钥
3. **阶段3**: 逐步迁移到新密钥
4. **阶段4**: 停用旧密钥

### 3. 紧急轮换流程
- 检测密钥泄露事件
- 立即撤销受影响密钥
- 生成和部署新密钥
- 更新所有相关服务

## 监控和审计

### 1. 使用量监控
```python
class KeyUsageMonitor:
    def __init__(self):
        self.usage_data = defaultdict(int)
    
    def track_usage(self, key_id, tokens_used):
        """跟踪API密钥使用量"""
        self.usage_data[key_id] += tokens_used
        
        # 检查使用量限制
        if self.usage_data[key_id] > USAGE_LIMIT:
            self.alert_excessive_usage(key_id)
```

### 2. 异常检测
- 异常地理位置访问
- 异常时间访问模式
- 突然的使用量激增
- 频繁的身份验证失败

### 3. 审计日志
```python
def log_key_usage(key_id, operation, success, metadata=None):
    """记录密钥使用审计日志"""
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "key_id": key_id,
        "operation": operation,
        "success": success,
        "metadata": metadata or {}
    }
    
    # 写入审计日志
    audit_logger.info(json.dumps(log_entry))
```

## 紧急响应流程

### 1. 密钥泄露响应
1. **立即行动**: 撤销泄露密钥
2. **调查**: 确定泄露范围和原因
3. **通知**: 通知相关团队和提供商
4. **恢复**: 部署新密钥和加强安全

### 2. 服务中断响应
1. **故障切换**: 切换到备份密钥或提供商
2. **诊断**: 确定中断原因
3. **修复**: 解决根本问题
4. **验证**: 确认服务恢复正常

## 多提供商策略

### 1. 故障转移配置
```yaml
# config/multi_provider.yaml
providers:
  - name: "openai"
    primary: true
    backup: "azure-openai"
    keys:
      primary: "${OPENAI_API_KEY}"
      backup: "${AZURE_OPENAI_API_KEY}"
  
  - name: "azure-openai"
    primary: false
    backup: "openai"
    keys:
      primary: "${AZURE_OPENAI_API_KEY}"
```

### 2. 负载均衡策略
- 基于成本的负载均衡
- 基于延迟的负载均衡
- 基于可用性的负载均衡

## 合规性和治理

### 1. 合规要求
- GDPR数据保护
- HIPAA医疗数据保护
- SOC 2安全合规
- ISO 27001信息安全

### 2. 治理框架
- 密钥审批流程
- 访问控制策略
- 定期安全审计
- 员工安全培训

## 工具和集成

### 1. 推荐工具
- **AWS Secrets Manager**: 企业级密钥管理
- **HashiCorp Vault**: 多云密钥管理
- **Azure Key Vault**: Azure生态集成
- **Google Secret Manager**: GCP原生解决方案

### 2. 监控集成
- **Datadog**: API监控和告警
- **Prometheus**: 使用量指标收集
- **Grafana**: 可视化仪表板
- **Sentry**: 错误监控和告警

## 相关资源
- [OWASP API安全指南](https://owasp.org/www-project-api-security/)
- [NIST密钥管理指南](https://csrc.nist.gov/projects/key-management)
- [云安全联盟最佳实践](https://cloudsecurityalliance.org/)
- [各云提供商安全文档](https://cloud.google.com/security/docs)