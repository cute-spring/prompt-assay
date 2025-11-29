# 金融术语与合规要求

## 1. 金融术语词典

### 1.1 银行业务术语

#### 1.1.1 贷款相关术语
```yaml
loan_terms:
  # 贷款类型
  personal_loan: ["个人贷款", "信用贷款", "消费贷款"]
  mortgage_loan: ["住房贷款", "按揭贷款", "房贷"]
  business_loan: ["企业贷款", "商业贷款", "经营贷款"]
  
  # 利率相关
  interest_rate: ["利率", "息率", "利息"]
  annual_rate: ["年利率", "年化利率", "年息"]
  fixed_rate: ["固定利率", "定息"]
  floating_rate: ["浮动利率", "浮息"]
  
  # 期限相关
  loan_term: ["贷款期限", "借款期限", "还款期"]
  short_term: ["短期", "短借"]
  long_term: ["长期", "长借"]
  
  # 额度相关
  loan_amount: ["贷款额度", "借款金额", "授信额度"]
  credit_limit: ["信用额度", "透支额度"]
  
  # 还款相关
  repayment: ["还款", "偿还", "还贷"]
  installment: ["分期", "分期付款"]
  principal: ["本金", "借款本金"]
  interest: ["利息", "贷款利息"]
```

#### 1.1.2 存款相关术语
```yaml
deposit_terms:
  # 账户类型
  savings_account: ["储蓄账户", "活期存款", "活期"]
  fixed_deposit: ["定期存款", "定存", "定期"]
  current_account: ["往来账户", "结算账户"]
  
  # 利率相关
  deposit_rate: ["存款利率", "存息"]
  interest_calculation: ["计息", "利息计算"]
  
  # 业务操作
  deposit: ["存款", "存入"]
  withdrawal: ["取款", "支取"]
  transfer: ["转账", "汇款"]
```

#### 1.1.3 信用卡术语
```yaml
credit_card_terms:
  # 卡片类型
  credit_card: ["信用卡", "贷记卡"]
  debit_card: ["借记卡", "储蓄卡"]
  
  # 费用相关
  annual_fee: ["年费", "年度费用"]
  transaction_fee: ["交易手续费", "手续费"]
  interest_charge: ["利息收费", "循环利息"]
  
  # 额度相关
  credit_limit: ["信用额度", "透支额度"]
  available_credit: ["可用额度", "剩余额度"]
  
  # 还款相关
  statement: ["账单", "对账单"]
  due_date: ["还款日", "到期日"]
  minimum_payment: ["最低还款额", "最低还款"]
```

### 1.2 证券业务术语

#### 1.2.1 股票投资术语
```yaml
stock_terms:
  # 股票类型
  stock: ["股票", "股份", "股权"]
  a_share: ["A股", "人民币普通股"]
  b_share: ["B股", "外资股"]
  
  # 价格相关
  stock_price: ["股价", "股票价格"]
  opening_price: ["开盘价", "开市价"]
  closing_price: ["收盘价", "收市价"]
  highest_price: ["最高价", "最高"]
  lowest_price: ["最低价", "最低"]
  
  # 交易相关
  trading: ["交易", "买卖"]
  buy: ["买入", "买进"]
  sell: ["卖出", "沽出"]
  volume: ["成交量", "交易量"]
  
  # 指标相关
  pe_ratio: ["市盈率", "PE比率"]
  pb_ratio: ["市净率", "PB比率"]
  dividend: ["股息", "分红"]
```

#### 1.2.2 基金投资术语
```yaml
fund_terms:
  # 基金类型
  mutual_fund: ["共同基金", "公募基金"]
  etf: ["交易所交易基金", "ETF"]
  index_fund: ["指数基金", "指数型基金"]
  
  # 净值相关
  net_value: ["净值", "单位净值"]
  nav: ["资产净值", "NAV"]
  
  # 费用相关
  management_fee: ["管理费", "基金管理费"]
  subscription_fee: ["申购费", "认购费"]
  redemption_fee: ["赎回费", "赎回事宜"]
  
  # 风险相关
  risk_level: ["风险等级", "风险级别"]
  return_rate: ["收益率", "回报率"]
```

#### 1.2.3 债券投资术语
```yaml
bond_terms:
  # 债券类型
  government_bond: ["国债", "政府债券"]
  corporate_bond: ["企业债", "公司债券"]
  financial_bond: ["金融债", "金融机构债券"]
  
  # 利率相关
  coupon_rate: ["票面利率", "息票率"]
  yield: ["收益率", "殖利率"]
  
  # 期限相关
  maturity: ["到期日", "期限"]
  term: ["存续期", "债券期限"]
  
  # 信用相关
  credit_rating: ["信用评级", "评级"]
  default_risk: ["违约风险", "信用风险"]
```

### 1.3 保险业务术语

#### 1.3.1 保险产品术语
```yaml
insurance_terms:
  # 保险类型
  life_insurance: ["人寿保险", "寿险"]
  health_insurance: ["健康保险", "医疗险"]
  property_insurance: ["财产保险", "财险"]
  car_insurance: ["车险", "汽车保险"]
  
  # 保单相关
  policy: ["保单", "保险合同"]
  premium: ["保费", "保险费"]
  coverage: ["保障", "保险责任"]
  
  # 理赔相关
  claim: ["理赔", "索赔"]
  reimbursement: ["报销", "补偿"]
  deductible: ["免赔额", "自负额"]
  
  # 受益人相关
  beneficiary: ["受益人", "保险金受益人"]
  insured: ["被保险人", "受保人"]
```

#### 1.3.2 风险管理术语
```yaml
risk_terms:
  # 风险类型
  investment_risk: ["投资风险", "理财风险"]
  market_risk: ["市场风险", "市况风险"]
  credit_risk: ["信用风险", "违约风险"]
  operational_risk: ["操作风险", "营运风险"]
  
  # 风险控制
  risk_control: ["风险控制", "风控"]
  risk_assessment: ["风险评估", "风险评价"]
  risk_disclosure: ["风险揭示", "风险披露"]
  
  # 风险指标
  var: ["风险价值", "VaR"]
  stress_testing: ["压力测试", "压力情景"]
```

## 2. 合规要求清单

### 2.1 银行业监管法规

#### 2.1.1 基本法规
```yaml
banking_regulations:
  - name: "中华人民共和国商业银行法"
    effective_date: "2015-10-01"
    scope: "所有商业银行业务"
    key_requirements:
      - "资本充足率要求"
      - "风险管理要求"
      - "业务合规要求"
      - "客户权益保护"
  
  - name: "银行业监督管理法"
    effective_date: "2006-01-01"
    scope: "银行业金融机构"
    key_requirements:
      - "机构设立和变更"
      - "业务范围监管"
      - "风险监管要求"
      - "处罚规定"
  
  - name: "个人贷款管理暂行办法"
    effective_date: "2010-02-12"
    scope: "个人贷款业务"
    key_requirements:
      - "贷款调查要求"
      - "风险评价要求"
      - "合同管理要求"
      - "支付管理要求"
```

#### 2.1.2 信用卡业务法规
```yaml
credit_card_regulations:
  - name: "商业银行信用卡业务监督管理办法"
    effective_date: "2011-01-13"
    scope: "信用卡业务"
    key_requirements:
      - "发卡业务管理"
      - "收单业务管理"
      - "风险管理要求"
      - "客户权益保护"
  
  - name: "银行卡业务管理办法"
    effective_date: "1999-01-05"
    scope: "银行卡业务"
    key_requirements:
      - "卡片发行管理"
      - "交易处理规则"
      - "风险管理要求"
      - "收费管理规定"
```

### 2.2 证券业务监管法规

#### 2.2.1 基本法规
```yaml
securities_regulations:
  - name: "中华人民共和国证券法"
    effective_date: "2020-03-01"
    scope: "证券发行和交易"
    key_requirements:
      - "证券发行规定"
      - "交易行为规范"
      - "信息披露要求"
      - "投资者保护"
  
  - name: "证券投资基金法"
    effective_date: "2015-04-24"
    scope: "证券投资基金"
    key_requirements:
      - "基金管理要求"
      - "基金运作规范"
      - "信息披露要求"
      - "投资者权益保护"
```

#### 2.2.2 投资者保护法规
```yaml
investor_protection:
  - name: "证券期货投资者适当性管理办法"
    effective_date: "2017-07-01"
    scope: "投资者适当性管理"
    key_requirements:
      - "投资者分类要求"
      - "产品风险分级"
      - "适当性匹配原则"
      - "风险揭示要求"
  
  - name: "上市公司信息披露管理办法"
    effective_date: "2021-05-01"
    scope: "上市公司信息披露"
    key_requirements:
      - "信息披露内容"
      - "披露时限要求"
      - "披露质量要求"
      - "违规处罚规定"
```

### 2.3 保险业务监管法规

#### 2.3.1 基本法规
```yaml
insurance_regulations:
  - name: "中华人民共和国保险法"
    effective_date: "2015-04-24"
    scope: "保险业务活动"
    key_requirements:
      - "保险合同规定"
      - "保险公司管理"
      - "保险经营规则"
      - "保险监管要求"
  
  - name: "健康保险管理办法"
    effective_date: "2019-12-01"
    scope: "健康保险业务"
    key_requirements:
      - "产品开发要求"
      - "销售管理规范"
      - "理赔服务要求"
      - "健康管理服务"
```

#### 2.3.2 消费者保护法规
```yaml
insurance_consumer_protection:
  - name: "人身保险产品信息披露管理办法"
    effective_date: "2022-11-01"
    scope: "人身保险产品"
    key_requirements:
      - "信息披露内容"
      - "披露方式要求"
      - "消费者权益保护"
      - "违规处罚规定"
```

### 2.4 反洗钱法规

#### 2.4.1 基本法规
```yaml
aml_regulations:
  - name: "中华人民共和国反洗钱法"
    effective_date: "2007-01-01"
    scope: "金融机构反洗钱"
    key_requirements:
      - "客户身份识别"
      - "大额交易报告"
      - "可疑交易报告"
      - "交易记录保存"
  
  - name: "金融机构反洗钱规定"
    effective_date: "2006-11-14"
    scope: "金融机构反洗钱"
    key_requirements:
      - "内控制度要求"
      - "客户风险评估"
      - "持续监控要求"
      - "培训教育要求"
```

#### 2.4.2 交易报告法规
```yaml
transaction_reporting:
  - name: "金融机构大额交易和可疑交易报告管理办法"
    effective_date: "2018-07-01"
    scope: "交易报告管理"
    key_requirements:
      - "大额交易标准"
      - "可疑交易识别"
      - "报告时限要求"
      - "报告内容规范"
```

### 2.5 数据隐私法规

#### 2.5.1 个人信息保护
```yaml
data_privacy:
  - name: "中华人民共和国个人信息保护法"
    effective_date: "2021-11-01"
    scope: "个人信息处理"
    key_requirements:
      - "个人信息定义"
      - "处理原则要求"
      - "个人权利保障"
      - "跨境传输规则"
  
  - name: "个人信用信息基础数据库管理暂行办法"
    effective_date: "2005-10-01"
    scope: "信用信息管理"
    key_requirements:
      - "信息采集规范"
      - "信息使用规则"
      - "信息安全保护"
      - "异议处理程序"
```

#### 2.5.2 数据安全法规
```yaml
data_security:
  - name: "中华人民共和国数据安全法"
    effective_date: "2021-09-01"
    scope: "数据安全保护"
    key_requirements:
      - "数据分类分级"
      - "数据安全保护"
      - "数据出境管理"
      - "安全监测预警"
  
  - name: "网络安全法"
    effective_date: "2017-06-01"
    scope: "网络安全保护"
    key_requirements:
      - "网络安全等级"
      - "关键信息基础设施"
      - "网络运营者义务"
      - "安全监测预警"
```

## 3. 风险指标定义

### 3.1 信用风险指标

#### 3.1.1 违约风险指标
```yaml
credit_risk_indicators:
  - name: "违约概率"
    definition: "借款人在未来一定时期内发生违约的可能性"
    measurement: "百分比表示，0-100%"
    threshold: "高风险: >5%, 中风险: 1-5%, 低风险: <1%"
    
  - name: "违约损失率"
    definition: "一旦违约发生，债权人可能遭受的损失比例"
    measurement: "百分比表示，0-100%"
    threshold: "高风险: >50%, 中风险: 20-50%, 低风险: <20%"
    
  - name: "风险暴露"
    definition: "可能发生损失的金额"
    measurement: "货币金额"
    threshold: "根据业务规模和资本充足率确定"
```

#### 3.1.2 信用评级指标
```yaml
credit_rating_indicators:
  - name: "信用评级"
    definition: "对借款人信用状况的综合评价"
    measurement: "AAA, AA, A, BBB, BB, B, CCC, CC, C, D"
    threshold: "投资级: BBB及以上, 投机级: BB及以下"
    
  - name: "评级展望"
    definition: "未来信用评级可能的变化方向"
    measurement: "正面, 稳定, 负面"
    threshold: "需要关注负面展望的客户"
```

### 3.2 市场风险指标

#### 3.2.1 价格风险指标
```yaml
market_risk_indicators:
  - name: "风险价值"
    definition: "在正常市场条件下，一定置信水平下的最大可能损失"
    measurement: "货币金额"
    threshold: "根据风险偏好和资本充足率确定"
    
  - name: "压力测试损失"
    definition: "在极端市场情景下的可能损失"
    measurement: "货币金额"
    threshold: "不应超过资本的特定比例"
    
  - name: "敏感性分析"
    definition: "市场因素变化对资产价值的影响"
    measurement: "基点价值或金额变化"
    threshold: "根据风险限额管理"
```

#### 3.2.2 流动性风险指标
```yaml
liquidity_risk_indicators:
  - name: "流动性覆盖率"
    definition: "优质流动性资产与未来30天净现金流出之比"
    measurement: "百分比"
    threshold: "监管要求 ≥ 100%"
    
  - name: "净稳定资金比率"
    definition: "可用稳定资金与所需稳定资金之比"
    measurement: "百分比"
    threshold: "监管要求 ≥ 100%"
```

### 3.3 操作风险指标

#### 3.3.1 内部控制指标
```yaml
operational_risk_indicators:
  - name: "内部控制缺陷数量"
    definition: "发现的内部控制缺陷数量"
    measurement: "数量"
    threshold: "重大缺陷: 0, 重要缺陷: ≤3, 一般缺陷: ≤10"
    
  - name: "操作风险事件数量"
    definition: "发生的操作风险事件数量"
    measurement: "数量"
    threshold: "根据业务规模和历史水平确定"
    
  - name: "损失金额"
    definition: "操作风险事件造成的损失金额"
    measurement: "货币金额"
    threshold: "根据风险偏好和盈利能力确定"
```

#### 3.3.2 合规风险指标
```yaml
compliance_risk_indicators:
  - name: "监管处罚次数"
    definition: "受到监管处罚的次数"
    measurement: "次数"
    threshold: "0次为最佳"
    
  - name: "合规检查发现问题数量"
    definition: "合规检查中发现的问题数量"
    measurement: "数量"
    threshold: "根据业务复杂程度确定"
    
  - name: "客户投诉数量"
    definition: "客户投诉的数量"
    measurement: "数量"
    threshold: "根据客户数量和业务量确定"
```

## 4. 附录

### 4.1 术语更新机制
- 定期评审和更新术语库
- 跟踪监管法规变化
- 及时添加新出现的金融术语
- 维护术语版本历史

### 4.2 合规要求跟踪
- 建立法规变化监测机制
- 定期评估合规影响
- 及时更新测试用例
- 保持与监管机构的沟通

### 4.3 风险指标监控
- 建立风险指标监测体系
- 设置风险预警阈值
- 定期报告风险状况
- 及时采取风险控制措施