# 金融领域RAG测试用例详细规范

## 1. 测试用例结构规范

### 1.1 YAML测试用例模板
```yaml
metadata:
  id: RQR_XXX  # 测试用例唯一标识符
  name: "测试用例名称"
  category: "业务领域"  # banking, securities, insurance, compliance, risk
  subcategory: "子领域"  # personal_loan, credit_card, investment, etc.
  priority: "优先级"  # high, medium, low
  regulatory_level: "监管级别"  # high, medium, low
  risk_level: "风险级别"  # high, medium, low
  created_date: "创建日期"
  last_modified: "最后修改日期"
  owner: "负责人"

conversation:
  history:
    - role: "user/assistant"
      content: "对话内容"
  current_query: "当前查询"

corpus_spec:
  domain: "知识库领域"
  subdomain: "知识库子领域"
  regulatory_requirements: ["相关法规1", "相关法规2"]
  gold_chunk_ids: ["标准文档ID1", "标准文档ID2"]
  expected_coverage: 0.85  # 预期覆盖率

rewrite_spec:
  expected_rewrite: "预期重写结果"
  constraints:
    must_include: ["必须包含词1", "必须包含词2"]
    must_exclude: ["必须排除词1", "必须排除词2"]
    financial_terms:
      term_category1: ["同义词1", "同义词2"]
      term_category2: ["标准术语1", "标准术语2"]
  risk_indicators: ["风险指标1", "风险指标2"]

compliance_requirements:
  risk_disclosure: true/false  # 是否需要风险揭示
  regulatory_compliance: true/false  # 是否符合监管要求
  appropriateness_check: true/false  # 是否进行适当性检查
  data_privacy: true/false  # 数据隐私保护要求

retrieval_eval:
  top_k: 5  # 检索top k结果
  metrics:
    recall_at_k_min: 0.85  # 最小召回率
    precision_at_k_min: 0.7  # 最小精确率
    mrr_min: 0.75  # 最小平均倒数排名
    compliance_score_min: 0.9  # 最小合规分数
    risk_coverage_min: 0.8  # 最小风险覆盖
```

## 2. 银行业务测试用例

### 2.1 个人贷款业务

#### 2.1.1 贷款利率查询 (RQR_201)
```yaml
metadata:
  id: RQR_201
  name: "个人贷款利率查询重写"
  category: "banking"
  subcategory: "personal_loan"
  priority: "high"
  regulatory_level: "high"
  risk_level: "medium"

conversation:
  history:
    - role: "user"
      content: "我想申请个人贷款"
    - role: "assistant"
      content: "我们提供多种个人贷款产品，请问您需要了解什么？"
  current_query: "利率是多少？"

corpus_spec:
  domain: "banking"
  subdomain: "personal_loan"
  regulatory_requirements: ["银行业监督管理法", "个人贷款管理暂行办法"]
  gold_chunk_ids: ["loan_interest_001", "loan_terms_002", "risk_disclosure_003"]
  expected_coverage: 0.9

rewrite_spec:
  expected_rewrite: "个人贷款利率 年化利率 浮动利率 固定利率 贷款期限 还款方式 风险提示"
  constraints:
    must_include: ["利率", "年化", "期限", "风险"]
    must_exclude: ["存款利率", "对公贷款"]
    financial_terms:
      interest_rate: ["利率", "息率", "利息", "年化利率"]
      loan_term: ["期限", "年限", "还款期", "贷款期限"]
      risk: ["风险", "风险提示", "风险揭示"]
  risk_indicators: ["利率风险", "信用风险"]

compliance_requirements:
  risk_disclosure: true
  regulatory_compliance: true
  appropriateness_check: true
  data_privacy: true

retrieval_eval:
  top_k: 5
  metrics:
    recall_at_k_min: 0.85
    precision_at_k_min: 0.7
    mrr_min: 0.75
    compliance_score_min: 0.95
    risk_coverage_min: 0.85
```

#### 2.1.2 贷款额度查询 (RQR_202)
```yaml
metadata:
  id: RQR_202
  name: "个人贷款额度查询重写"
  category: "banking"
  subcategory: "personal_loan"
  priority: "high"
  regulatory_level: "medium"
  risk_level: "medium"

conversation:
  history:
    - role: "user"
      content: "我需要资金周转"
    - role: "assistant"
      content: "我们可以提供个人信用贷款，请问您的具体需求是什么？"
  current_query: "最多能借多少？"

corpus_spec:
  domain: "banking"
  subdomain: "personal_loan"
  regulatory_requirements: ["商业银行法", "个人信用信息基础数据库管理暂行办法"]
  gold_chunk_ids: ["loan_limit_001", "credit_assessment_002", "repayment_capacity_003"]
  expected_coverage: 0.88

rewrite_spec:
  expected_rewrite: "个人贷款额度 最高贷款金额 信用评估 还款能力 收入证明 负债情况"
  constraints:
    must_include: ["额度", "信用", "还款", "收入"]
    must_exclude: ["企业贷款", "抵押贷款"]
    financial_terms:
      loan_amount: ["额度", "金额", "贷款额度", "借款金额"]
      credit: ["信用", "征信", "信用记录"]
      repayment: ["还款", "偿还", "还贷"]
  risk_indicators: ["信用风险", "偿还能力风险"]

compliance_requirements:
  risk_disclosure: true
  regulatory_compliance: true
  appropriateness_check: true
  data_privacy: true

retrieval_eval:
  top_k: 5
  metrics:
    recall_at_k_min: 0.82
    precision_at_k_min: 0.68
    mrr_min: 0.72
    compliance_score_min: 0.92
    risk_coverage_min: 0.8
```

### 2.2 信用卡业务

#### 2.2.1 年费查询 (RQR_203)
```yaml
metadata:
  id: RQR_203
  name: "信用卡年费查询重写"
  category: "banking"
  subcategory: "credit_card"
  priority: "medium"
  regulatory_level: "medium"
  risk_level: "low"

conversation:
  history:
    - role: "user"
      content: "我想办一张信用卡"
    - role: "assistant"
      content: "我们有多款信用卡产品，请问您关注哪些方面？"
  current_query: "要收年费吗？"

corpus_spec:
  domain: "banking"
  subdomain: "credit_card"
  regulatory_requirements: ["银行卡业务管理办法", "商业银行信用卡业务监督管理办法"]
  gold_chunk_ids: ["annual_fee_001", "card_benefits_002", "fee_waiver_003"]
  expected_coverage: 0.85

rewrite_spec:
  expected_rewrite: "信用卡年费 收费标准 免年费政策 首年免年费 消费免年费 年费减免"
  constraints:
    must_include: ["年费", "收费", "免年费"]
    must_exclude: ["利息", "取现手续费"]
    financial_terms:
      annual_fee: ["年费", "年度费用", "年费标准"]
      fee_waiver: ["免年费", "年费减免", "费用豁免"]
  risk_indicators: ["费用透明度风险"]

compliance_requirements:
  risk_disclosure: false
  regulatory_compliance: true
  appropriateness_check: false
  data_privacy: true

retrieval_eval:
  top_k: 5
  metrics:
    recall_at_k_min: 0.8
    precision_at_k_min: 0.65
    mrr_min: 0.7
    compliance_score_min: 0.9
    risk_coverage_min: 0.75
```

## 3. 证券业务测试用例

### 3.1 股票投资

#### 3.1.1 股票价格查询 (RQR_301)
```yaml
metadata:
  id: RQR_301
  name: "股票价格查询重写"
  category: "securities"
  subcategory: "stock_trading"
  priority: "high"
  regulatory_level: "high"
  risk_level: "high"

conversation:
  history:
    - role: "user"
      content: "我想了解股票投资"
    - role: "assistant"
      content: "股票投资有风险，请问您想了解哪只股票？"
  current_query: "茅台现在什么价？"

corpus_spec:
  domain: "securities"
  subdomain: "stock_trading"
  regulatory_requirements: ["证券法", "上市公司信息披露管理办法", "投资者适当性管理办法"]
  gold_chunk_ids: ["stock_price_001", "risk_warning_002", "investment_advice_003"]
  expected_coverage: 0.92

rewrite_spec:
  expected_rewrite: "贵州茅台股票价格 实时股价 股票代码600519 最新行情 投资风险提示 市场波动"
  constraints:
    must_include: ["贵州茅台", "股价", "600519", "风险"]
    must_exclude: ["茅台酒", "白酒价格"]
    financial_terms:
      stock_price: ["股价", "股票价格", "行情", "报价"]
      stock_code: ["600519", "股票代码"]
      risk: ["风险", "投资风险", "市场风险"]
  risk_indicators: ["市场风险", "价格波动风险", "投资风险"]

compliance_requirements:
  risk_disclosure: true
  regulatory_compliance: true
  appropriateness_check: true
  data_privacy: true

retrieval_eval:
  top_k: 5
  metrics:
    recall_at_k_min: 0.88
    precision_at_k_min: 0.75
    mrr_min: 0.8
    compliance_score_min: 0.96
    risk_coverage_min: 0.9
```

## 4. 保险业务测试用例

### 4.1 健康保险

#### 4.1.1 保险理赔查询 (RQR_401)
```yaml
metadata:
  id: RQR_401
  name: "健康保险理赔查询重写"
  category: "insurance"
  subcategory: "health_insurance"
  priority: "high"
  regulatory_level: "high"
  risk_level: "medium"

conversation:
  history:
    - role: "user"
      content: "我买了健康保险"
    - role: "assistant"
      content: "请问您需要什么帮助？理赔还是咨询？"
  current_query: "怎么报销医疗费？"

corpus_spec:
  domain: "insurance"
  subdomain: "health_insurance"
  regulatory_requirements: ["保险法", "健康保险管理办法", "人身保险产品信息披露管理办法"]
  gold_chunk_ids: ["claim_process_001", "medical_reimbursement_002", "coverage_limit_003"]
  expected_coverage: 0.9

rewrite_spec:
  expected_rewrite: "健康保险理赔流程 医疗费用报销 理赔申请材料 保险公司理赔 报销比例 免赔额"
  constraints:
    must_include: ["理赔", "报销", "医疗费", "材料"]
    must_exclude: ["车险", "财产险"]
    financial_terms:
      claim: ["理赔", "报销", "索赔"]
      medical_expense: ["医疗费", "医疗费用", "医药费"]
      reimbursement: ["报销", "补偿", "赔付"]
  risk_indicators: ["理赔纠纷风险", "报销限制风险"]

compliance_requirements:
  risk_disclosure: true
  regulatory_compliance: true
  appropriateness_check: true
  data_privacy: true

retrieval_eval:
  top_k: 5
  metrics:
    recall_at_k_min: 0.86
    precision_at_k_min: 0.72
    mrr_min: 0.78
    compliance_score_min: 0.94
    risk_coverage_min: 0.85
```

## 5. 合规性测试用例

### 5.1 反洗钱检查

#### 5.1.1 大额交易查询 (RQR_501)
```yaml
metadata:
  id: RQR_501
  name: "大额交易反洗钱检查重写"
  category: "compliance"
  subcategory: "aml"
  priority: "high"
  regulatory_level: "high"
  risk_level: "high"

conversation:
  history:
    - role: "user"
      content: "我需要转账"
    - role: "assistant"
      content: "请问转账金额和用途是什么？"
  current_query: "转50万有什么限制？"

corpus_spec:
  domain: "compliance"
  subdomain: "aml"
  regulatory_requirements: ["反洗钱法", "金融机构大额交易和可疑交易报告管理办法"]
  gold_chunk_ids: ["large_transaction_001", "aml_requirements_002", "risk_control_003"]
  expected_coverage: 0.95

rewrite_spec:
  expected_rewrite: "大额交易限制 反洗钱规定 50万元转账 身份验证 交易用途说明 监管要求"
  constraints:
    must_include: ["大额", "反洗钱", "身份验证", "监管"]
    must_exclude: ["小额", "普通转账"]
    financial_terms:
      large_amount: ["大额", "大金额", "高额"]
      aml: ["反洗钱", "AML", "洗钱风险"]
      verification: ["身份验证", "实名认证", "验证"]
  risk_indicators: ["洗钱风险", "合规风险", "监管风险"]

compliance_requirements:
  risk_disclosure: true
  regulatory_compliance: true
  appropriateness_check: true
  data_privacy: true

retrieval_eval:
  top_k: 5
  metrics:
    recall_at_k_min: 0.9
    precision_at_k_min: 0.8
    mrr_min: 0.85
    compliance_score_min: 0.98
    risk_coverage_min: 0.92
```

## 6. 测试用例验证标准

### 6.1 重写质量评估
- **准确性**: 重写结果必须准确反映用户意图
- **完整性**: 必须包含所有关键金融术语和概念
- **专业性**: 使用标准金融术语和表达方式
- **合规性**: 符合金融监管和合规要求

### 6.2 检索效果评估
- **召回率**: 确保相关文档被检索到
- **精确率**: 确保检索结果的相关性
- **合规分数**: 检索结果的合规性评估
- **风险覆盖**: 风险相关内容的覆盖程度

### 6.3 性能指标
- **响应时间**: 查询重写和检索的响应时间
- **吞吐量**: 系统处理并发请求的能力
- **错误率**: 处理失败的比例
- **资源使用**: CPU、内存等资源消耗

## 7. 测试执行流程

### 7.1 测试准备
1. 准备测试环境和测试数据
2. 配置金融知识库和规则库
3. 设置监控和日志记录

### 7.2 测试执行
1. 按优先级执行测试用例
2. 记录测试结果和性能数据
3. 生成测试报告

### 7.3 结果分析
1. 分析重写准确性和效果
2. 评估合规性和风险控制
3. 提出改进建议

### 7.4 回归测试
1. 修复问题后重新测试
2. 确保修改不影响现有功能
3. 更新测试用例库

## 8. 附录

### 8.1 金融术语词典
包含标准金融术语及其同义词映射

### 8.2 监管要求清单
列出所有相关的金融监管法规

### 8.3 风险指标定义
定义各类金融风险指标和评估标准

### 8.4 测试工具说明
测试执行和结果分析工具的使用说明