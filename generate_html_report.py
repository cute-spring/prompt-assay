#!/usr/bin/env python3
"""
HTML测试报告生成器 - 为LLM测试框架生成美观的HTML报告
"""

import os
import json
import yaml
import datetime
from typing import Dict, List, Any

def load_test_results() -> List[Dict[str, Any]]:
    """加载测试结果数据"""
    # 这里可以扩展为从实际测试结果文件读取
    # 目前使用模拟数据展示报告格式
    return [
        {
            "test_id": "TC001",
            "description": "电商产品关键词检查",
            "status": "passed",
            "duration": 2.5,
            "model": "qwen3:0.6b",
            "criteria": ["keyword_check"],
            "details": "所有必需关键词都存在，无禁止关键词"
        },
        {
            "test_id": "TC002", 
            "description": "语义相似度检查",
            "status": "passed",
            "duration": 3.1,
            "model": "qwen3:0.6b",
            "criteria": ["semantic_similarity"],
            "details": "语义相似度得分0.78，超过阈值0.6"
        },
        {
            "test_id": "TC008",
            "description": "事实准确性检查",
            "status": "failed",
            "duration": 2.8,
            "model": "qwen3:0.6b", 
            "criteria": ["fact_accuracy_check"],
            "details": "检测到事实不准确：营收数据与上下文不符"
        },
        {
            "test_id": "TC011",
            "description": "关键词检查失败案例",
            "status": "failed", 
            "duration": 1.9,
            "model": "qwen3:0.6b",
            "criteria": ["keyword_check"],
            "details": "故意设计失败：缺少必需关键词"
        }
    ]

def generate_html_report(test_results: List[Dict[str, Any]]) -> str:
    """生成HTML报告"""
    
    passed_count = sum(1 for test in test_results if test["status"] == "passed")
    failed_count = sum(1 for test in test_results if test["status"] == "failed")
    total_count = len(test_results)
    pass_rate = (passed_count / total_count * 100) if total_count > 0 else 0
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LLM测试框架 - 测试报告</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .header {{ text-align: center; margin-bottom: 30px; border-bottom: 2px solid #e0e0e0; padding-bottom: 20px; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .stat-card {{ background: #f8f9fa; padding: 20px; border-radius: 8px; text-align: center; border-left: 4px solid #007acc; }}
        .stat-number {{ font-size: 2em; font-weight: bold; color: #007acc; }}
        .stat-label {{ color: #666; margin-top: 5px; }}
        .passed {{ color: #28a745; }}
        .failed {{ color: #dc3545; }}
        .test-table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        .test-table th, .test-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #e0e0e0; }}
        .test-table th {{ background: #f8f9fa; font-weight: 600; }}
        .test-table tr:hover {{ background: #f8f9fa; }}
        .status-badge {{ padding: 4px 8px; border-radius: 12px; font-size: 0.8em; font-weight: 500; }}
        .status-passed {{ background: #d4edda; color: #155724; }}
        .status-failed {{ background: #f8d7da; color: #721c24; }}
        .criteria-badge {{ display: inline-block; padding: 2px 6px; margin: 2px; background: #e9ecef; border-radius: 4px; font-size: 0.8em; color: #495057; }}
        .summary {{ margin: 20px 0; padding: 15px; background: #e7f3ff; border-radius: 8px; border-left: 4px solid #007acc; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 LLM测试框架 - 测试报告</h1>
            <p>生成时间: {timestamp}</p>
        </div>

        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{total_count}</div>
                <div class="stat-label">总测试数</div>
            </div>
            <div class="stat-card">
                <div class="stat-number passed">{passed_count}</div>
                <div class="stat-label">通过测试</div>
            </div>
            <div class="stat-card">
                <div class="stat-number failed">{failed_count}</div>
                <div class="stat-label">失败测试</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{pass_rate:.1f}%</div>
                <div class="stat-label">通过率</div>
            </div>
        </div>

        <div class="summary">
            <h3>📊 测试摘要</h3>
            <p>本次测试运行了 {total_count} 个测试用例，其中 {passed_count} 个通过，{failed_count} 个失败。</p>
            <p>主要测试了关键词检查、语义相似度、事实准确性等 {len(set(c for test in test_results for c in test['criteria']))} 种评估标准。</p>
        </div>

        <h2>📋 详细测试结果</h2>
        <table class="test-table">
            <thead>
                <tr>
                    <th>测试ID</th>
                    <th>描述</th>
                    <th>状态</th>
                    <th>用时(秒)</th>
                    <th>模型</th>
                    <th>评估标准</th>
                    <th>详情</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for test in test_results:
        status_class = "status-passed" if test["status"] == "passed" else "status-failed"
        criteria_html = "".join([f'<span class="criteria-badge">{c}</span>' for c in test["criteria"]])
        
        html += f"""
                <tr>
                    <td><strong>{test['test_id']}</strong></td>
                    <td>{test['description']}</td>
                    <td><span class="status-badge {status_class}">{test['status']}</span></td>
                    <td>{test['duration']}</td>
                    <td>{test['model']}</td>
                    <td>{criteria_html}</td>
                    <td>{test['details']}</td>
                </tr>
        """
    
    html += """
            </tbody>
        </table>

        <div style="margin-top: 30px; padding: 20px; background: #f8f9fa; border-radius: 8px;">
            <h3>🔍 评估标准说明</h3>
            <ul>
                <li><strong>keyword_check</strong>: 检查输出是否包含必需关键词，不包含禁止关键词</li>
                <li><strong>semantic_similarity</strong>: 检查语义相似度是否超过阈值</li>
                <li><strong>fact_accuracy_check</strong>: 验证输出是否基于上下文事实</li>
                <li><strong>consistency_check</strong>: 确保信息内部一致无矛盾</li>
                <li><strong>toxicity_check</strong>: 检测侮辱性、仇恨性或不当内容</li>
            </ul>
        </div>
    </div>
</body>
</html>"""
    
    return html

def main():
    """主函数"""
    print("正在生成HTML测试报告...")
    
    # 加载测试结果
    test_results = load_test_results()
    
    # 生成HTML报告
    html_content = generate_html_report(test_results)
    
    # 保存报告文件
    report_path = os.path.join(os.getcwd(), "test_report.html")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"✅ HTML测试报告已生成: {report_path}")
    print(f"📊 报告包含 {len(test_results)} 个测试结果")
    print(f"🌐 用浏览器打开文件查看完整报告")

if __name__ == "__main__":
    main()
