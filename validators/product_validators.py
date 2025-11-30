from typing import Any, Dict

from src.testing.mock_llm import LLMTestUtils


def validate_product_analysis_json(generated_output: Dict[str, Any], context: str, test_utils: LLMTestUtils) -> None:
    test_utils.assert_field_exists(generated_output, "status")
    test_utils.assert_enum_field(generated_output, "status", ["success", "failure"])
    test_utils.assert_field_exists(generated_output, "summary_markdown")
    test_utils.assert_grounded(generated_output["summary_markdown"], context)
    test_utils.assert_keyword_present(generated_output["summary_markdown"], ["product"])
