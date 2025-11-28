"""
复杂JSON结构验证器示例
演示如何使用TestUtils的新功能来验证混合类型的JSON结构
"""
from typing import Dict, Any
from src.framework.utils import TestUtils


def validate_complex_product_analysis(generated_output: Dict[str, Any], context: str, test_utils: TestUtils) -> None:
    """
    验证复杂的产品分析JSON结构
    
    期望的JSON结构:
    {
        "status": "success" | "failure" | "partial",  # 枚举类型
        "summary_markdown": "# Markdown内容...",      # Markdown格式文本
        "confidence_score": 0.95,                      # 数值类型
        "products": [                                  # 数组类型
            {
                "name": "产品名称",                   # 字符串类型
                "score": 0.92,                        # 数值类型
                "features": ["feature1", "feature2"]   # 字符串数组
            }
        ],
        "metadata": {                                  # 嵌套对象
            "analysis_date": "2024-01-01",            # 字符串类型
            "version": 1                              # 数值类型
        }
    }
    """
    
    # 定义JSON Schema用于验证
    schema = {
        "status": {
            "type": "str",
            "enum": ["success", "failure", "partial"],
            "required": True
        },
        "summary_markdown": {
            "type": "str",
            "required": True
        },
        "confidence_score": {
            "type": "float",
            "required": False
        },
        "products": {
            "type": "list",
            "required": True,
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "str", "required": True},
                    "score": {"type": "float", "required": True},
                    "features": {
                        "type": "list",
                        "items": {"type": "str"},
                        "required": False
                    }
                }
            }
        },
        "metadata": {
            "type": "object",
            "required": False,
            "properties": {
                "analysis_date": {"type": "str", "required": False},
                "version": {"type": "int", "required": False}
            }
        }
    }
    
    # 使用JSON Schema验证
    test_utils.assert_json_schema(generated_output, schema)
    
    # 额外的语义验证
    test_utils.assert_markdown_format(generated_output["summary_markdown"])
    
    # 验证summary是否基于提供的context
    test_utils.assert_grounded(generated_output["summary_markdown"], context)
    
    # 验证confidence_score在合理范围内（如果存在）
    if "confidence_score" in generated_output:
        score = generated_output["confidence_score"]
        if not 0 <= score <= 1:
            raise AssertionError(f"confidence_score should be between 0 and 1, got {score}")
    
    # 验证products数组中的score也在合理范围内
    for product in generated_output["products"]:
        if not 0 <= product["score"] <= 1:
            raise AssertionError(f"Product score should be between 0 and 1, got {product['score']}")


def validate_mixed_content_response(generated_output: Dict[str, Any], context: str, test_utils: TestUtils) -> None:
    """
    验证混合内容类型的响应
    包含：枚举字段、Markdown文本、数值、嵌套对象、数组
    """
    
    # 基本字段存在性检查
    required_fields = ["analysis_type", "content", "rating"]
    for field in required_fields:
        test_utils.assert_field_exists(generated_output, field)
    
    # 类型检查
    test_utils.assert_field_type(generated_output, "analysis_type", str)
    test_utils.assert_field_type(generated_output, "content", str)
    test_utils.assert_field_type(generated_output, "rating", (int, float))
    
    # 枚举值检查
    test_utils.assert_enum_field(generated_output, "analysis_type", ["technical", "business", "user"])
    
    # Markdown格式检查
    test_utils.assert_markdown_format(generated_output["content"])
    
    # Grounding检查
    test_utils.assert_grounded(generated_output["content"], context)
    
    # 数值范围检查
    rating = generated_output["rating"]
    if not 1 <= rating <= 5:
        raise AssertionError(f"Rating should be between 1 and 5, got {rating}")
    
    # 可选字段的类型检查
    if "tags" in generated_output:
        test_utils.assert_field_type(generated_output, "tags", list)
        for tag in generated_output["tags"]:
            test_utils.assert_field_type({"tag": tag}, "tag", str)
    
    if "metadata" in generated_output:
        test_utils.assert_field_type(generated_output, "metadata", dict)