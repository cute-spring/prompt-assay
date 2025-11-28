# 多提供商故障转移最佳实践

## 概述
本文档提供LLM测试框架中多提供商故障转移策略的全面指南，确保服务高可用性和业务连续性。

## 设计原则

### 1. 冗余性
- 维护多个LLM提供商集成
- 确保功能等效性
- 避免单点故障

### 2. 自动故障检测
- 实时监控提供商健康状况
- 自动检测服务降级
- 快速故障切换机制

### 3. 优雅降级
- 在主要提供商不可用时保持基本功能
- 提供有意义的错误信息
- 确保用户体验连续性

## 架构模式

### 1. 主动-备用模式
```python
class FailoverManager:
    def __init__(self):
        self.primary_provider = "openai"
        self.backup_providers = ["azure-openai", "anthropic"]
        self.current_provider = self.primary_provider
    
    def get_client(self):
        """获取当前有效的客户端"""
        try:
            return self._create_client(self.current_provider)
        except ProviderError:
            # 故障转移到备用提供商
            return self.failover()
    
    def failover(self):
        """执行故障转移"""
        for backup in self.backup_providers:
            try:
                client = self._create_client(backup)
                self.current_provider = backup
                self._log_failover(backup)
                return client
            except ProviderError:
                continue
        
        raise AllProvidersDownError("All LLM providers are unavailable")
```

### 2. 负载均衡模式
```python
class LoadBalancer:
    def __init__(self, providers):
        self.providers = providers
        self.health_status = {p: True for p in providers}
        self.performance_metrics = {p: [] for p in providers}
    
    def select_provider(self):
        """基于健康状态和性能选择提供商"""
        healthy_providers = [
            p for p, healthy in self.health_status.items() 
            if healthy
        ]
        
        if not healthy_providers:
            raise NoHealthyProvidersError()
        
        # 基于性能权重选择
        return self._weighted_selection(healthy_providers)
    
    def update_health(self, provider, success, response_time):
        """更新提供商健康状态"""
        self.performance_metrics[provider].append(response_time)
        
        # 简单的健康检查逻辑
        if not success:
            self.health_status[provider] = False
            self._schedule_health_check(provider)
```

### 3. 电路断路器模式
```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, reset_timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half-open
    
    def execute(self, operation):
        """受电路断路器保护的执行"""
        if self.state == "open":
            if time.time() - self.last_failure_time > self.reset_timeout:
                self.state = "half-open"
            else:
                raise CircuitBreakerOpenError()
        
        try:
            result = operation()
            if self.state == "half-open":
                self.state = "closed"
                self.failure_count = 0
            return result
        except Exception as e:
            self._record_failure()
            raise
    
    def _record_failure(self):
        """记录失败并可能打开断路器"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "open"
```

## 提供商配置管理

### 1. 统一配置格式
```yaml
# config/providers.yaml
providers:
  openai:
    enabled: true
    priority: 1
    config:
      api_key: ${OPENAI_API_KEY}
      model: gpt-4-turbo
      timeout: 30
    health_check:
      endpoint: /health
      interval: 60
      timeout: 5
  
  azure-openai:
    enabled: true
    priority: 2
    config:
      api_key: ${AZURE_OPENAI_API_KEY}
      endpoint: ${AZURE_OPENAI_ENDPOINT}
      deployment: gpt-4
      timeout: 30
```

### 2. 动态配置加载
```python
def load_provider_config():
    """加载和管理提供商配置"""
    config = load_yaml("config/providers.yaml")
    
    # 环境变量替换
    for provider_name, provider_config in config["providers"].items():
        if provider_config.get("enabled", True):
            resolve_env_vars(provider_config["config"])
    
    return config
```

## 健康检查和监控

### 1. 健康检查实现
```python
def health_check_provider(provider_config):
    """执行提供商健康检查"""
    try:
        client = create_client(provider_config)
        
        # 简单的ping测试
        start_time = time.time()
        response = client.chat.completions.create(
            model=provider_config["model"],
            messages=[{"role": "user", "content": "ping"}],
            max_tokens=1
        )
        response_time = time.time() - start_time
        
        return {
            "healthy": True,
            "response_time": response_time,
            "error": None
        }
    
    except Exception as e:
        return {
            "healthy": False,
            "response_time": None,
            "error": str(e)
        }
```

### 2. 监控仪表板
```python
class ProviderMonitor:
    def __init__(self):
        self.metrics = {
            "success_rate": defaultdict(list),
            "response_time": defaultdict(list),
            "error_codes": defaultdict(Counter)
        }
    
    def record_metrics(self, provider, success, response_time, error_code=None):
        """记录提供商性能指标"""
        timestamp = time.time()
        
        self.metrics["success_rate"][provider].append((timestamp, success))
        self.metrics["response_time"][provider].append((timestamp, response_time))
        
        if error_code:
            self.metrics["error_codes"][provider][error_code] += 1
```

## 故障转移策略

### 1. 基于响应时间的故障转移
```python
def response_time_based_failover():
    """基于响应时间的智能故障转移"""
    current_provider = get_current_provider()
    current_performance = get_performance_metrics(current_provider)
    
    # 检查是否超过阈值
    if current_performance["avg_response_time"] > RESPONSE_TIME_THRESHOLD:
        alternatives = find_better_providers(current_performance)
        
        if alternatives:
            return switch_to_provider(alternatives[0])
    
    return current_provider
```

### 2. 基于错误率的故障转移
```python
def error_rate_based_failover():
    """基于错误率的故障转移"""
    current_provider = get_current_provider()
    error_rate = calculate_error_rate(current_provider)
    
    if error_rate > ERROR_RATE_THRESHOLD:
        # 寻找错误率较低的备用提供商
        healthy_providers = [
            p for p in get_all_providers()
            if calculate_error_rate(p) <= ERROR_RATE_THRESHOLD
        ]
        
        if healthy_providers:
            return switch_to_provider(healthy_providers[0])
    
    return current_provider
```

## 测试策略

### 1. 故障注入测试
```python
def test_failover_scenarios():
    """测试各种故障转移场景"""
    
    # 测试1: 主要提供商完全故障
    with mock_provider_failure("openai"):
        result = execute_with_failover()
        assert result.provider == "azure-openai"
    
    # 测试2: 性能降级
    with mock_provider_slow("openai", delay=10):
        result = execute_with_failover()
        assert result.provider == "azure-openai"
    
    # 测试3: 所有提供商故障
    with mock_all_providers_down():
        with pytest.raises(AllProvidersDownError):
            execute_with_failover()
```

### 2. 混沌工程测试
```python
def chaos_engineering_tests():
    """混沌工程测试方案"""
    
    # 网络分区测试
    simulate_network_partition("openai")
    
    # 延迟 spike 测试
    inject_latency("azure-openai", mean=1000, std=500)
    
    # 错误注入测试
    inject_errors("anthropic", error_rate=0.3)
```

## 部署和运维

### 1. 蓝绿部署
```yaml
# deployment.yaml
strategy:
  type: blue-green
  providers:
    blue:
      - openai
      - azure-openai
    green:
      - anthropic
      - cohere
```

### 2. 金丝雀发布
```python
def canary_release(new_provider):
    """金丝雀发布新提供商"""
    
    # 第一阶段: 1%流量
    if random.random() < 0.01:
        return new_provider
    
    # 第二阶段: 5%流量（如果第一阶段成功）
    if is_provider_healthy(new_provider):
        if random.random() < 0.05:
            return new_provider
    
    # 默认返回当前提供商
    return get_current_provider()
```

## 监控和告警

### 1. 关键监控指标
- 提供商可用性（uptime）
- 平均响应时间
- 错误率和错误类型
- 使用量和配额利用率
- 成本和使用效率

### 2. 告警规则
```yaml
alert_rules:
  - name: "provider-down"
    condition: "availability < 0.95"
    severity: "critical"
    duration: "5m"
  
  - name: "high-latency"
    condition: "response_time_p95 > 5000"
    severity: "warning"
    duration: "10m"
  
  - name: "error-spike"
    condition: "error_rate > 0.1"
    severity: "critical"
    duration: "2m"
```

## 成本优化

### 1. 成本感知路由
```python
def cost_aware_routing():
    """基于成本的智能路由"""
    providers = get_available_providers()
    
    # 计算每个提供商的成本得分
    cost_scores = {}
    for provider in providers:
        cost_per_token = get_cost_per_token(provider)
        performance_score = get_performance_score(provider)
        
        # 综合成本和性能
        cost_scores[provider] = calculate_score(cost_per_token, performance_score)
    
    # 选择成本效益最高的提供商
    return min(cost_scores.items(), key=lambda x: x[1])[0]
```

### 2. 预算控制
```python
def enforce_budget_limits():
    """强制执行预算限制"""
    monthly_budget = get_monthly_budget()
    current_spend = get_current_month_spend()
    
    if current_spend >= monthly_budget * 0.9:
        # 接近预算限制，切换到成本更低的提供商
        switch_to_low_cost_providers()
    
    if current_spend >= monthly_budget:
        # 超过预算，启用严格限制
        enable_strict_cost_controls()
```

## 相关资源
- [微软云设计模式](https://docs.microsoft.com/azure/architecture/patterns/)
- [Netflix混沌工程实践](https://netflix.github.io/chaosmonkey/)
- [Google SRE工作手册](https://sre.google/workbook/table-of-contents/)
- [AWS故障注入最佳实践](https://aws.amazon.com/builders-library/introduction-to-chaos-engineering/)