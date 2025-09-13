#!/usr/bin/env python3
"""
Unit test for test artifact generation functions (T015)
Tests the generate-tests.sh utilities and test creation logic

⚠️ CRITICAL: This test MUST FAIL initially before test generation is implemented
"""

import pytest
import subprocess
import json
from pathlib import Path

class TestTestGenerator:
    """Unit tests for test artifact generation utility functions"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def generate_tests_script(self, repo_root):
        """Path to generate-tests.sh utility script"""
        script_path = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'
        if not script_path.exists():
            pytest.skip("generate-tests.sh not found - setup phase incomplete")
        return script_path

    @pytest.fixture
    def minimal_spec(self, tmp_path):
        """Create minimal specification for testing"""
        spec_content = """# Minimal Test Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST validate input data
- **FR-002**: System MUST process requests correctly
- **FR-003**: System MUST handle errors gracefully

### User Scenarios & Testing *(mandatory)*

#### Primary User Story
As a user, I want reliable data processing.

#### Acceptance Scenarios
1. **Given** valid input, **When** processing, **Then** success response
2. **Given** invalid input, **When** processing, **Then** error response
"""
        spec_file = tmp_path / "spec.md"
        spec_file.write_text(spec_content)
        return spec_file

    @pytest.fixture
    def complex_spec(self, tmp_path):
        """Create complex specification for comprehensive testing"""
        spec_content = """# Complex Test Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST authenticate users via OAuth2
- **FR-002**: System MUST authorize access to resources
- **FR-003**: System MUST log all authentication attempts
- **FR-004**: System MUST handle session expiration
- **FR-005**: System MUST support multi-factor authentication

### User Scenarios & Testing *(mandatory)*

#### Primary User Story
As a user, I want secure access to my account.

#### Acceptance Scenarios
1. **Given** valid credentials, **When** logging in, **Then** access granted
2. **Given** invalid credentials, **When** logging in, **Then** access denied
3. **Given** expired session, **When** accessing resource, **Then** re-authentication required
4. **Given** MFA enabled, **When** logging in, **Then** second factor requested

### Technical Requirements
- OAuth2 compliance
- JWT token management
- Rate limiting for login attempts
- Audit logging for security events
"""
        spec_file = tmp_path / "spec.md"
        spec_file.write_text(spec_content)
        return spec_file

    def test_generate_tests_function_exists(self, generate_tests_script):
        """
        GIVEN: The generate-tests.sh script
        WHEN: I check for core test generation functions
        THEN: Functions should be defined and available

        NOTE: This test MUST FAIL before test generation functions are implemented
        """
        functions_to_check = [
            'generate_contract_tests',
            'generate_integration_tests',
            'generate_unit_tests',
            'extract_functional_requirements',
            'parse_acceptance_scenarios'
        ]

        for func_name in functions_to_check:
            result = subprocess.run([
                'bash', '-c', f'source {generate_tests_script} && declare -f {func_name}'
            ], capture_output=True, text=True)

            # This will fail until test generation functions are implemented
            assert result.returncode == 0, f"{func_name} function not defined - implement test generation utilities"

    def test_functional_requirements_extraction(self, generate_tests_script, minimal_spec):
        """
        GIVEN: A specification with functional requirements
        WHEN: extract_functional_requirements is called
        THEN: Should return all FR-XXX requirements with descriptions

        NOTE: This test MUST FAIL before requirements extraction is implemented
        """
        result = subprocess.run([
            'bash', '-c',
            f'source {generate_tests_script} && extract_functional_requirements "{minimal_spec}" --json'
        ], capture_output=True, text=True)

        # This will fail until requirements extraction is implemented
        assert result.returncode == 0, f"Requirements extraction failed: {result.stderr}"

        # Parse JSON output
        try:
            requirements = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Invalid JSON output from requirements extraction: {result.stdout}")

        # Should extract all FR-XXX requirements
        assert len(requirements) == 3, f"Expected 3 requirements, got {len(requirements)}"

        expected_requirements = ['FR-001', 'FR-002', 'FR-003']
        for req_id in expected_requirements:
            req_found = any(req.get('id') == req_id for req in requirements)
            assert req_found, f"Requirement {req_id} not extracted"

        # Requirements should have descriptions
        for req in requirements:
            assert 'description' in req, f"Requirement missing description: {req}"
            assert len(req['description']) > 10, f"Requirement description too short: {req}"

    def test_acceptance_scenarios_parsing(self, generate_tests_script, minimal_spec):
        """
        GIVEN: A specification with acceptance scenarios
        WHEN: parse_acceptance_scenarios is called
        THEN: Should extract Given-When-Then scenarios

        NOTE: This test MUST FAIL before scenario parsing is implemented
        """
        result = subprocess.run([
            'bash', '-c',
            f'source {generate_tests_script} && parse_acceptance_scenarios "{minimal_spec}" --json'
        ], capture_output=True, text=True)

        # This will fail until scenario parsing is implemented
        assert result.returncode == 0, f"Scenarios parsing failed: {result.stderr}"

        try:
            scenarios = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Invalid JSON output from scenarios parsing: {result.stdout}")

        # Should extract Given-When-Then scenarios
        assert len(scenarios) >= 2, f"Expected at least 2 scenarios, got {len(scenarios)}"

        for scenario in scenarios:
            # Each scenario should have given, when, then components
            assert 'given' in scenario, f"Scenario missing 'given': {scenario}"
            assert 'when' in scenario, f"Scenario missing 'when': {scenario}"
            assert 'then' in scenario, f"Scenario missing 'then': {scenario}"

    def test_contract_test_generation(self, generate_tests_script, minimal_spec, tmp_path):
        """
        GIVEN: A specification with functional requirements
        WHEN: generate_contract_tests is called
        THEN: Should create contract test files that validate API behavior

        NOTE: This test MUST FAIL before contract test generation is implemented
        """
        output_dir = tmp_path / "contract_tests"

        result = subprocess.run([
            'bash', '-c',
            f'source {generate_tests_script} && generate_contract_tests "{minimal_spec}" "{output_dir}"'
        ], capture_output=True, text=True)

        # This will fail until contract test generation is implemented
        assert result.returncode == 0, f"Contract test generation failed: {result.stderr}"

        # Should create contract test directory
        assert output_dir.exists(), "Contract tests directory not created"

        # Should create test files based on functional requirements
        test_files = list(output_dir.glob("*.py"))
        assert len(test_files) > 0, "No contract test files generated"

        # Check that test files contain relevant content
        for test_file in test_files:
            with open(test_file) as f:
                content = f.read()

            # Contract tests should validate API contracts
            contract_indicators = ['contract', 'api', 'schema', 'response', 'request']
            found_indicators = [ind for ind in contract_indicators if ind.lower() in content.lower()]
            assert len(found_indicators) >= 2, f"Contract test missing API validation content: {test_file}"

    def test_integration_test_generation(self, generate_tests_script, complex_spec, tmp_path):
        """
        GIVEN: A complex specification with multiple requirements
        WHEN: generate_integration_tests is called
        THEN: Should create integration test files that validate end-to-end scenarios

        NOTE: This test MUST FAIL before integration test generation is implemented
        """
        output_dir = tmp_path / "integration_tests"

        result = subprocess.run([
            'bash', '-c',
            f'source {generate_tests_script} && generate_integration_tests "{complex_spec}" "{output_dir}"'
        ], capture_output=True, text=True)

        # This will fail until integration test generation is implemented
        assert result.returncode == 0, f"Integration test generation failed: {result.stderr}"

        assert output_dir.exists(), "Integration tests directory not created"

        test_files = list(output_dir.glob("*.py"))
        assert len(test_files) > 0, "No integration test files generated"

        # Integration tests should test workflows and user scenarios
        for test_file in test_files:
            with open(test_file) as f:
                content = f.read()

            integration_indicators = ['workflow', 'scenario', 'end-to-end', 'integration', 'user']
            found_indicators = [ind for ind in integration_indicators if ind.lower() in content.lower()]
            assert len(found_indicators) >= 1, f"Integration test missing workflow content: {test_file}"

    def test_unit_test_generation(self, generate_tests_script, minimal_spec, tmp_path):
        """
        GIVEN: A specification with functional requirements
        WHEN: generate_unit_tests is called
        THEN: Should create unit test files for individual components

        NOTE: This test MUST FAIL before unit test generation is implemented
        """
        output_dir = tmp_path / "unit_tests"

        result = subprocess.run([
            'bash', '-c',
            f'source {generate_tests_script} && generate_unit_tests "{minimal_spec}" "{output_dir}"'
        ], capture_output=True, text=True)

        # This will fail until unit test generation is implemented
        assert result.returncode == 0, f"Unit test generation failed: {result.stderr}"

        assert output_dir.exists(), "Unit tests directory not created"

        test_files = list(output_dir.glob("*.py"))
        assert len(test_files) > 0, "No unit test files generated"

        # Unit tests should test individual functions and components
        for test_file in test_files:
            with open(test_file) as f:
                content = f.read()

            unit_indicators = ['function', 'method', 'class', 'component', 'unit']
            found_indicators = [ind for ind in unit_indicators if ind.lower() in content.lower()]
            assert len(found_indicators) >= 1, f"Unit test missing component testing content: {test_file}"

    def test_comprehensive_test_artifact_generation(self, generate_tests_script, complex_spec, tmp_path):
        """
        GIVEN: A complex specification
        WHEN: Full test generation is performed
        THEN: Should create complete test directory structure

        NOTE: This test MUST FAIL before comprehensive test generation is implemented
        """
        feature_dir = tmp_path / "001-full-feature"
        feature_dir.mkdir()

        # Copy spec to feature directory
        (feature_dir / "spec.md").write_text(complex_spec.read_text())

        result = subprocess.run([
            str(generate_tests_script),
            str(feature_dir / "spec.md"),
            str(feature_dir)
        ], capture_output=True, text=True)

        # This will fail until comprehensive test generation is implemented
        assert result.returncode == 0, f"Comprehensive test generation failed: {result.stderr}"

        # Should create complete test directory structure
        tests_dir = feature_dir / "tests"
        assert tests_dir.exists(), "Tests directory not created"

        # Should create all test type subdirectories
        expected_dirs = ['contract', 'integration', 'unit']
        for test_type in expected_dirs:
            test_dir = tests_dir / test_type
            assert test_dir.exists(), f"{test_type} test directory not created"

            # Each directory should contain test files
            test_files = list(test_dir.glob("*.py"))
            assert len(test_files) > 0, f"No {test_type} test files created"

    def test_test_generation_with_json_output(self, generate_tests_script, minimal_spec, tmp_path):
        """
        GIVEN: A specification
        WHEN: generate_tests is called with --json flag
        THEN: Should provide JSON summary of generated tests

        NOTE: This test MUST FAIL before JSON output is implemented
        """
        feature_dir = tmp_path / "json-output-feature"
        feature_dir.mkdir()

        result = subprocess.run([
            str(generate_tests_script),
            "--json",
            str(minimal_spec),
            str(feature_dir)
        ], capture_output=True, text=True)

        # This will fail until JSON output is implemented
        assert result.returncode == 0, f"JSON output generation failed: {result.stderr}"

        try:
            output = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Invalid JSON output: {result.stdout}")

        # JSON output should summarize generated tests
        expected_fields = [
            'tests_generated',
            'contract_tests',
            'integration_tests',
            'unit_tests',
            'total_tests'
        ]

        for field in expected_fields:
            assert field in output, f"JSON output missing field: {field}"

        assert isinstance(output['total_tests'], int), "total_tests should be integer"
        assert output['total_tests'] > 0, "Should generate some tests"

    def test_failing_test_generation_for_tdd(self, generate_tests_script, minimal_spec, tmp_path):
        """
        GIVEN: Generated test files
        WHEN: Tests are executed
        THEN: All tests should fail initially (TDD red phase)

        NOTE: This test MUST FAIL before TDD-compliant test generation is implemented
        """
        feature_dir = tmp_path / "tdd-feature"
        feature_dir.mkdir()

        # Generate tests
        result = subprocess.run([
            str(generate_tests_script),
            str(minimal_spec),
            str(feature_dir)
        ], capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Test generation not working yet")

        tests_dir = feature_dir / "tests"
        if not tests_dir.exists():
            pytest.skip("Tests not generated")

        # Try to run the generated tests
        try:
            test_result = subprocess.run([
                'python', '-m', 'pytest', str(tests_dir), '--tb=no', '-q'
            ], capture_output=True, text=True, timeout=30)

            # Tests MUST fail initially for TDD compliance
            # This will fail until TDD-compliant generation is implemented
            assert test_result.returncode != 0, \
                "Generated tests should fail initially (TDD red phase) - tests are passing unexpectedly"

            # Should have failure indicators
            output = test_result.stdout.lower()
            failure_indicators = ['failed', 'error', 'not implemented', 'todo']
            found_indicators = [ind for ind in failure_indicators if ind in output]

            assert len(found_indicators) > 0, \
                f"Generated tests not failing as expected for TDD: {test_result.stdout}"

        except subprocess.TimeoutExpired:
            pytest.fail("Generated tests taking too long - may have infinite loops")
        except FileNotFoundError:
            pytest.skip("pytest not available for testing")

    def test_test_generation_error_handling(self, generate_tests_script, tmp_path):
        """
        GIVEN: Invalid inputs to test generation
        WHEN: generate_tests encounters errors
        THEN: Should provide clear error messages and appropriate exit codes

        NOTE: This test MUST FAIL before error handling is implemented
        """
        # Test missing spec file
        non_existent_spec = tmp_path / "missing.md"

        result = subprocess.run([
            str(generate_tests_script),
            str(non_existent_spec),
            str(tmp_path)
        ], capture_output=True, text=True)

        # This will fail until error handling is implemented
        assert result.returncode != 0, "Should fail for missing spec file - error handling not implemented"

        error_msg = result.stderr.lower()
        assert 'not found' in error_msg or 'missing' in error_msg, \
            f"Missing file error not clear: {result.stderr}"

        # Test invalid spec format
        invalid_spec = tmp_path / "invalid.md"
        invalid_spec.write_text("# Invalid Spec\nNo requirements section.")

        result = subprocess.run([
            str(generate_tests_script),
            "--validate",
            str(invalid_spec),
            str(tmp_path)
        ], capture_output=True, text=True)

        # Should validate spec format
        if result.returncode != 0:
            error_msg = result.stderr.lower()
            assert 'requirements' in error_msg or 'invalid' in error_msg, \
                f"Invalid spec error not informative: {result.stderr}"

    def test_test_generation_performance(self, generate_tests_script, tmp_path):
        """
        GIVEN: A large specification with many requirements
        WHEN: generate_tests processes it
        THEN: Should complete within reasonable time

        NOTE: This test MUST FAIL before performance optimization is implemented
        """
        # Create large spec with many requirements
        large_spec_content = """# Large Performance Test Feature

## Requirements *(mandatory)*

### Functional Requirements
"""

        # Add many functional requirements
        for i in range(50):
            large_spec_content += f"- **FR-{i:03d}**: System MUST handle requirement {i}\n"

        large_spec_content += """

### User Scenarios & Testing *(mandatory)*

#### Primary User Story
As a user, I want comprehensive functionality.

#### Acceptance Scenarios
"""

        # Add many scenarios
        for i in range(25):
            large_spec_content += f"{i+1}. **Given** condition {i}, **When** action {i}, **Then** result {i}\n"

        large_spec = tmp_path / "large.md"
        large_spec.write_text(large_spec_content)

        import time
        start_time = time.time()

        result = subprocess.run([
            str(generate_tests_script),
            str(large_spec),
            str(tmp_path / "large_feature")
        ], capture_output=True, text=True, timeout=60)

        end_time = time.time()
        duration = end_time - start_time

        # This will fail until performance is acceptable
        assert result.returncode == 0, f"Large spec test generation failed: {result.stderr}"

        # Should complete reasonably quickly (less than 15 seconds for 50 requirements)
        assert duration < 15.0, f"Test generation too slow: {duration:.2f}s - optimize performance"

        # Should generate tests for all requirements
        tests_dir = tmp_path / "large_feature" / "tests"
        if tests_dir.exists():
            all_test_files = list(tests_dir.rglob("*.py"))
            assert len(all_test_files) > 10, "Large spec should generate many test files"

if __name__ == "__main__":
    pytest.main([__file__])