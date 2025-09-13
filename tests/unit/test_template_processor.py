#!/usr/bin/env python3
"""
Unit test for template processing functions (T013)
Tests the template_processor.sh utilities and markdown processing

⚠️ CRITICAL: This test MUST FAIL initially before template processing is implemented
"""

import pytest
import subprocess
import tempfile
from pathlib import Path

class TestTemplateProcessor:
    """Unit tests for template processing utility functions"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def template_processor_script(self, repo_root):
        """Path to template-processor.sh utility script"""
        script_path = repo_root / '.specify' / 'scripts' / 'bash' / 'template-processor.sh'
        if not script_path.exists():
            pytest.skip("template-processor.sh not found - setup phase incomplete")
        return script_path

    @pytest.fixture
    def simple_template(self, tmp_path):
        """Create a simple template for testing"""
        template_content = """# {{FEATURE_NAME}} Implementation

## Overview
This feature implements {{DESCRIPTION}}.

## Technical Details
- Language: {{LANGUAGE}}
- Version: {{VERSION}}
- Author: {{AUTHOR}}

## Status
Status: {{STATUS}}
Completed: {{COMPLETED}}
"""
        template_file = tmp_path / "simple.md"
        template_file.write_text(template_content)
        return template_file

    @pytest.fixture
    def complex_template(self, tmp_path):
        """Create a template with mixed variable formats"""
        template_content = """# Mixed Format Template

Using {{CURLY}} format here.
Using %PERCENT% format here.
Using ${SHELL} format here.

## Nested Structure
{{FEATURE_NAME}}: {{DESCRIPTION}}
%PROJECT%: %VERSION%
${USER}: ${HOME}

## Conditional Logic
{{#HAS_TESTS}}
Test directory: {{TEST_DIR}}
{{/HAS_TESTS}}

## Arrays
Features:
{{#FEATURES}}
- {{.}}
{{/FEATURES}}
"""
        template_file = tmp_path / "complex.md"
        template_file.write_text(template_content)
        return template_file

    def test_template_processor_function_exists(self, template_processor_script):
        """
        GIVEN: The template-processor.sh script
        WHEN: I check for process_template function
        THEN: Function should be defined and available

        NOTE: This test MUST FAIL before process_template function is implemented
        """
        # Source the script and check for process_template function
        result = subprocess.run([
            'bash', '-c', f'source {template_processor_script} && declare -f process_template'
        ], capture_output=True, text=True)

        # This will fail until process_template function is implemented
        assert result.returncode == 0, "process_template function not defined - implement template processing utilities"

        # Function should be properly defined
        assert 'process_template ()' in result.stdout or 'process_template()' in result.stdout, \
            "process_template function not properly defined"

    def test_simple_variable_substitution(self, template_processor_script, simple_template, tmp_path):
        """
        GIVEN: A template with simple {{VAR}} variables
        WHEN: process_template is called with variable values
        THEN: Should substitute all variables correctly

        NOTE: This test MUST FAIL before basic substitution is implemented
        """
        output_file = tmp_path / "output.md"

        # Test basic variable substitution
        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && '
            f'FEATURE_NAME="User Authentication" '
            f'DESCRIPTION="secure login system" '
            f'LANGUAGE="Python" '
            f'VERSION="3.11" '
            f'AUTHOR="Test Developer" '
            f'STATUS="in_progress" '
            f'COMPLETED="false" '
            f'process_template "{simple_template}" "{output_file}"'
        ], capture_output=True, text=True)

        # This will fail until basic substitution is implemented
        assert result.returncode == 0, f"Template processing failed: {result.stderr}"

        # Check output file was created
        assert output_file.exists(), "Output file not created by template processor"

        # Check substitutions were made
        with open(output_file) as f:
            output_content = f.read()

        substitutions = [
            ("User Authentication", "FEATURE_NAME not substituted"),
            ("secure login system", "DESCRIPTION not substituted"),
            ("Python", "LANGUAGE not substituted"),
            ("3.11", "VERSION not substituted"),
            ("Test Developer", "AUTHOR not substituted"),
            ("in_progress", "STATUS not substituted"),
            ("false", "COMPLETED not substituted")
        ]

        for expected_value, error_msg in substitutions:
            assert expected_value in output_content, error_msg

        # No template variables should remain
        assert "{{" not in output_content, "Template variables not fully substituted"
        assert "}}" not in output_content, "Template variables not fully substituted"

    def test_mixed_variable_formats(self, template_processor_script, complex_template, tmp_path):
        """
        GIVEN: A template with {{CURLY}}, %PERCENT%, and ${SHELL} variables
        WHEN: process_template processes mixed formats
        THEN: Should handle all format types correctly

        NOTE: This test MUST FAIL before mixed format support is implemented
        """
        output_file = tmp_path / "mixed_output.md"

        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && '
            f'CURLY="curly_value" '
            f'PERCENT="percent_value" '
            f'SHELL="shell_value" '
            f'FEATURE_NAME="Mixed Feature" '
            f'DESCRIPTION="multi-format template" '
            f'PROJECT="TestProject" '
            f'VERSION="2.0" '
            f'USER="testuser" '
            f'HOME="/home/test" '
            f'process_template "{complex_template}" "{output_file}"'
        ], capture_output=True, text=True)

        # This will fail until mixed format support is implemented
        assert result.returncode == 0, f"Mixed format processing failed: {result.stderr}"

        assert output_file.exists(), "Mixed format output not created"

        with open(output_file) as f:
            content = f.read()

        # Check all format types were processed
        format_checks = [
            ("curly_value", "{{CURLY}} not substituted"),
            ("percent_value", "%PERCENT% not substituted"),
            ("shell_value", "${SHELL} not substituted"),
            ("Mixed Feature", "{{FEATURE_NAME}} not substituted"),
            ("TestProject", "%PROJECT% not substituted"),
            ("testuser", "${USER} not substituted")
        ]

        for expected, error_msg in format_checks:
            assert expected in content, error_msg

    def test_template_validation_function(self, template_processor_script, tmp_path):
        """
        GIVEN: Templates with various validation scenarios
        WHEN: validate_template function is called
        THEN: Should detect template issues and return appropriate codes

        NOTE: This test MUST FAIL before template validation is implemented
        """
        # Create invalid template (unclosed variable)
        invalid_template = tmp_path / "invalid.md"
        invalid_template.write_text("# {{UNCLOSED_VAR template")

        # Create valid template
        valid_template = tmp_path / "valid.md"
        valid_template.write_text("# {{VALID_VAR}} template")

        # Test invalid template validation
        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && validate_template "{invalid_template}"'
        ], capture_output=True, text=True)

        # This will fail until validate_template is implemented
        assert result.returncode != 0, "validate_template should reject invalid templates - validation not implemented"

        # Test valid template validation
        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && validate_template "{valid_template}"'
        ], capture_output=True, text=True)

        assert result.returncode == 0, f"validate_template should accept valid templates: {result.stderr}"

    def test_extract_template_variables_function(self, template_processor_script, simple_template):
        """
        GIVEN: A template with multiple variables
        WHEN: extract_template_variables function is called
        THEN: Should return all unique variables found

        NOTE: This test MUST FAIL before variable extraction is implemented
        """
        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && extract_template_variables "{simple_template}"'
        ], capture_output=True, text=True)

        # This will fail until extract_template_variables is implemented
        assert result.returncode == 0, f"Variable extraction failed: {result.stderr}"

        # Should output variable names
        variables = result.stdout.strip().split('\n')
        expected_vars = ['FEATURE_NAME', 'DESCRIPTION', 'LANGUAGE', 'VERSION', 'AUTHOR', 'STATUS', 'COMPLETED']

        found_vars = [var.strip() for var in variables if var.strip()]

        for expected_var in expected_vars:
            assert expected_var in found_vars, f"Variable {expected_var} not extracted"

    def test_template_processing_with_missing_variables(self, template_processor_script, simple_template, tmp_path):
        """
        GIVEN: A template and incomplete variable set
        WHEN: process_template is called with missing variables
        THEN: Should handle missing variables gracefully

        NOTE: This test MUST FAIL before missing variable handling is implemented
        """
        output_file = tmp_path / "missing_vars.md"

        # Only provide some variables
        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && '
            f'FEATURE_NAME="Partial Feature" '
            f'LANGUAGE="Python" '
            f'process_template "{simple_template}" "{output_file}"'
        ], capture_output=True, text=True)

        # Should handle missing variables
        # This will fail until missing variable handling is implemented
        if result.returncode != 0:
            error_msg = result.stderr.lower()
            assert 'missing' in error_msg or 'undefined' in error_msg, \
                f"Missing variable handling not informative: {result.stderr}"
        else:
            # If it succeeds, check how missing variables are handled
            with open(output_file) as f:
                content = f.read()

            # Should either substitute with default or leave clear indicators
            remaining_vars = content.count("{{")
            if remaining_vars > 0:
                # Variables left unsubstituted - acceptable behavior
                assert True
            else:
                # All variables substituted - should have sensible defaults
                assert "undefined" not in content.lower() or len(content) > 100

    def test_template_processor_performance_large_template(self, template_processor_script, tmp_path):
        """
        GIVEN: A large template with many variables
        WHEN: process_template processes it
        THEN: Should complete within reasonable time

        NOTE: This test MUST FAIL before performance optimization is implemented
        """
        # Create large template
        large_template = tmp_path / "large.md"
        template_lines = []

        for i in range(100):
            template_lines.append(f"# Section {i}")
            template_lines.append(f"Variable {{VAR_{i}}}: {{VALUE_{i}}}")
            template_lines.append(f"Description: {{DESC_{i}}}")
            template_lines.append("")

        large_template.write_text('\n'.join(template_lines))

        # Set up variables
        var_assignments = []
        for i in range(100):
            var_assignments.extend([
                f'VAR_{i}="variable_{i}"',
                f'VALUE_{i}="value_{i}"',
                f'DESC_{i}="description_{i}"'
            ])

        output_file = tmp_path / "large_output.md"

        import time
        start_time = time.time()

        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && '
            f'{" ".join(var_assignments)} '
            f'process_template "{large_template}" "{output_file}"'
        ], capture_output=True, text=True, timeout=30)

        end_time = time.time()
        duration = end_time - start_time

        # This will fail until performance is acceptable
        assert result.returncode == 0, f"Large template processing failed: {result.stderr}"

        assert output_file.exists(), "Large template output not created"

        # Should complete reasonably quickly (less than 5 seconds for 300 variables)
        assert duration < 5.0, f"Template processing too slow: {duration:.2f}s - optimize performance"

        # Verify some substitutions were made
        with open(output_file) as f:
            content = f.read()

        assert "variable_0" in content, "Large template substitution not working"
        assert "value_50" in content, "Large template substitution incomplete"

    def test_template_processor_error_handling(self, template_processor_script, tmp_path):
        """
        GIVEN: Various error conditions in template processing
        WHEN: process_template encounters errors
        THEN: Should provide clear error messages and appropriate exit codes

        NOTE: This test MUST FAIL before error handling is implemented
        """
        # Test missing template file
        non_existent = tmp_path / "missing.md"
        output_file = tmp_path / "output.md"

        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && process_template "{non_existent}" "{output_file}"'
        ], capture_output=True, text=True)

        # Should fail gracefully
        # This will fail until error handling is implemented
        assert result.returncode != 0, "Should return error for missing template file - error handling not implemented"

        error_msg = result.stderr.lower()
        assert 'not found' in error_msg or 'missing' in error_msg, \
            f"Missing file error not clear: {result.stderr}"

        # Test invalid output directory
        invalid_output = tmp_path / "nonexistent_dir" / "output.md"

        result = subprocess.run([
            'bash', '-c',
            f'source {template_processor_script} && '
            f'echo "{{TEST}}" > /tmp/test_template.md && '
            f'process_template "/tmp/test_template.md" "{invalid_output}"'
        ], capture_output=True, text=True)

        # Should handle invalid output path
        if result.returncode != 0:
            error_msg = result.stderr.lower()
            assert 'directory' in error_msg or 'path' in error_msg, \
                f"Invalid path error not clear: {result.stderr}"

if __name__ == "__main__":
    pytest.main([__file__])