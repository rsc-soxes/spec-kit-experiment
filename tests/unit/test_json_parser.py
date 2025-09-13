#!/usr/bin/env python3
"""
Unit test for JSON parsing functions (T012)
Tests the parse_json and related utilities from common.sh

⚠️ CRITICAL: This test MUST FAIL initially before JSON parsing is implemented
"""

import pytest
import subprocess
import json
import tempfile
from pathlib import Path

class TestJSONParser:
    """Unit tests for JSON parsing utility functions"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def common_script(self, repo_root):
        """Path to common.sh utility script"""
        script_path = repo_root / '.specify' / 'scripts' / 'bash' / 'common.sh'
        if not script_path.exists():
            pytest.skip("common.sh not found - setup phase incomplete")
        return script_path

    @pytest.fixture
    def valid_json_file(self, tmp_path):
        """Create a valid JSON file for testing"""
        json_data = {
            "name": "test-feature",
            "version": "1.0.0",
            "description": "Test JSON parsing functionality",
            "features": ["parsing", "validation", "error-handling"],
            "config": {
                "enabled": True,
                "timeout": 30,
                "retries": 3
            }
        }

        json_file = tmp_path / "test.json"
        with open(json_file, 'w') as f:
            json.dump(json_data, f, indent=2)

        return json_file

    @pytest.fixture
    def invalid_json_file(self, tmp_path):
        """Create an invalid JSON file for testing error handling"""
        invalid_content = """
        {
            "name": "invalid-json",
            "description": "This JSON is malformed"
            "missing_comma": true
            "unclosed_bracket": {
        """

        invalid_file = tmp_path / "invalid.json"
        invalid_file.write_text(invalid_content)

        return invalid_file

    def test_parse_json_function_exists(self, common_script):
        """
        GIVEN: The common.sh script
        WHEN: I check for parse_json function
        THEN: Function should be defined and available

        NOTE: This test MUST FAIL before parse_json function is implemented
        """
        # Source the script and check for parse_json function
        result = subprocess.run([
            'bash', '-c', f'source {common_script} && declare -f parse_json'
        ], capture_output=True, text=True)

        # This will fail until parse_json function is implemented in common.sh
        assert result.returncode == 0, "parse_json function not defined - implement JSON parsing utilities"

        # Function should be properly defined
        assert 'parse_json ()' in result.stdout or 'parse_json()' in result.stdout, \
            "parse_json function not properly defined"

    def test_parse_json_basic_functionality(self, common_script, valid_json_file):
        """
        GIVEN: A valid JSON file and jq query
        WHEN: parse_json function is called
        THEN: Should return correct value

        NOTE: This test MUST FAIL before parse_json implementation is complete
        """
        # Test basic field extraction
        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && parse_json "{valid_json_file}" ".name"'
        ], capture_output=True, text=True)

        # This will fail until parse_json is properly implemented
        assert result.returncode == 0, f"parse_json failed: {result.stderr}"

        output = result.stdout.strip()
        assert output == "test-feature", f"Expected 'test-feature', got '{output}'"

    def test_parse_json_nested_object_access(self, common_script, valid_json_file):
        """
        GIVEN: A JSON file with nested objects
        WHEN: parse_json accesses nested fields
        THEN: Should return correct nested values

        NOTE: This test MUST FAIL before nested object parsing is implemented
        """
        # Test nested field access
        test_cases = [
            ('.config.enabled', 'true'),
            ('.config.timeout', '30'),
            ('.config.retries', '3')
        ]

        for query, expected in test_cases:
            result = subprocess.run([
                'bash', '-c',
                f'source {common_script} && parse_json "{valid_json_file}" "{query}"'
            ], capture_output=True, text=True)

            # This will fail until nested parsing is implemented
            assert result.returncode == 0, f"Nested parsing failed for {query}: {result.stderr}"

            output = result.stdout.strip()
            assert output == expected, f"Query {query}: expected '{expected}', got '{output}'"

    def test_parse_json_array_handling(self, common_script, valid_json_file):
        """
        GIVEN: A JSON file with arrays
        WHEN: parse_json accesses array elements
        THEN: Should handle arrays correctly

        NOTE: This test MUST FAIL before array parsing is implemented
        """
        # Test array length
        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && parse_json "{valid_json_file}" ".features | length"'
        ], capture_output=True, text=True)

        # This will fail until array handling is implemented
        assert result.returncode == 0, f"Array length parsing failed: {result.stderr}"

        output = result.stdout.strip()
        assert output == "3", f"Expected array length 3, got '{output}'"

        # Test array element access
        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && parse_json "{valid_json_file}" ".features[0]"'
        ], capture_output=True, text=True)

        assert result.returncode == 0, f"Array element parsing failed: {result.stderr}"

        output = result.stdout.strip()
        assert output == "parsing", f"Expected 'parsing', got '{output}'"

    def test_parse_json_error_handling_invalid_json(self, common_script, invalid_json_file):
        """
        GIVEN: An invalid JSON file
        WHEN: parse_json attempts to parse it
        THEN: Should return error and provide meaningful error message

        NOTE: This test MUST FAIL before error handling is implemented
        """
        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && parse_json "{invalid_json_file}" ".name"'
        ], capture_output=True, text=True)

        # Should fail with invalid JSON
        # This will fail until error handling is implemented
        assert result.returncode != 0, "Should return error code for invalid JSON - error handling not implemented"

        # Error message should be informative
        error_msg = result.stderr.lower()
        error_indicators = ['invalid', 'json', 'parse', 'error']
        found_indicators = [ind for ind in error_indicators if ind in error_msg]

        assert len(found_indicators) >= 2, f"Error message not informative enough: {result.stderr}"

    def test_parse_json_error_handling_missing_file(self, common_script, tmp_path):
        """
        GIVEN: A non-existent JSON file path
        WHEN: parse_json attempts to parse it
        THEN: Should handle missing file gracefully

        NOTE: This test MUST FAIL before file validation is implemented
        """
        non_existent = tmp_path / "does_not_exist.json"

        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && parse_json "{non_existent}" ".anything"'
        ], capture_output=True, text=True)

        # Should fail gracefully
        # This will fail until missing file handling is implemented
        assert result.returncode != 0, "Should return error code for missing file - file validation not implemented"

        # Error message should mention file not found
        error_msg = result.stderr.lower()
        assert 'not found' in error_msg or 'missing' in error_msg, \
            f"Missing file error message unclear: {result.stderr}"

    def test_parse_json_default_value_functionality(self, common_script, valid_json_file):
        """
        GIVEN: A JSON query that returns null or missing field
        WHEN: parse_json is called with a default value
        THEN: Should return the default value

        NOTE: This test MUST FAIL before default value handling is implemented
        """
        # Test with missing field and default value
        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && parse_json "{valid_json_file}" ".nonexistent_field" "default_value"'
        ], capture_output=True, text=True)

        # This will fail until default value functionality is implemented
        assert result.returncode == 0, f"Default value handling failed: {result.stderr}"

        output = result.stdout.strip()
        assert output == "default_value", f"Expected 'default_value', got '{output}'"

    def test_parse_json_performance_with_large_file(self, common_script, tmp_path):
        """
        GIVEN: A reasonably large JSON file
        WHEN: parse_json processes it
        THEN: Should complete within reasonable time

        NOTE: This test MUST FAIL before performance optimization is implemented
        """
        # Create a larger JSON file for performance testing
        large_data = {
            "items": [{"id": i, "name": f"item_{i}", "active": i % 2 == 0} for i in range(1000)]
        }

        large_file = tmp_path / "large.json"
        with open(large_file, 'w') as f:
            json.dump(large_data, f)

        import time
        start_time = time.time()

        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && parse_json "{large_file}" ".items | length"'
        ], capture_output=True, text=True, timeout=10)

        end_time = time.time()
        duration = end_time - start_time

        # This will fail until performance is acceptable
        assert result.returncode == 0, f"Large file parsing failed: {result.stderr}"

        output = result.stdout.strip()
        assert output == "1000", f"Expected '1000', got '{output}'"

        # Should complete reasonably quickly (less than 2 seconds for 1000 items)
        assert duration < 2.0, f"JSON parsing too slow: {duration:.2f}s - optimize performance"

    def test_create_json_function_exists_and_works(self, common_script):
        """
        GIVEN: The common.sh script
        WHEN: I use the create_json function
        THEN: Should generate valid JSON output

        NOTE: This test MUST FAIL before create_json function is implemented
        """
        # Test create_json function
        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && create_json name=test version=1.0 enabled=true'
        ], capture_output=True, text=True)

        # This will fail until create_json function is implemented
        assert result.returncode == 0, f"create_json function failed: {result.stderr}"

        # Output should be valid JSON
        output = result.stdout.strip()
        try:
            parsed = json.loads(output)
            assert parsed["name"] == "test"
            assert parsed["version"] == "1.0"
            assert parsed["enabled"] == "true"
        except json.JSONDecodeError:
            pytest.fail(f"create_json output is not valid JSON: {output}")

    def test_validate_json_schema_function(self, common_script, valid_json_file):
        """
        GIVEN: A JSON file and required field list
        WHEN: validate_json_schema function is called
        THEN: Should validate required fields exist

        NOTE: This test MUST FAIL before schema validation is implemented
        """
        # Test schema validation with required fields
        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && validate_json_schema "{valid_json_file}" name version config'
        ], capture_output=True, text=True)

        # This will fail until validate_json_schema is implemented
        assert result.returncode == 0, f"Schema validation failed: {result.stderr}"

        # Test with missing required field
        result = subprocess.run([
            'bash', '-c',
            f'source {common_script} && validate_json_schema "{valid_json_file}" name nonexistent_field'
        ], capture_output=True, text=True)

        # Should fail when required field is missing
        assert result.returncode != 0, "Schema validation should fail for missing required field"

if __name__ == "__main__":
    pytest.main([__file__])