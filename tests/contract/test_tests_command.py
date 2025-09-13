#!/usr/bin/env python3
"""
Contract test for /tests command (T005)
This test validates JSON schema from contracts/tests-command.json

⚠️ CRITICAL: This test MUST FAIL initially before implementation exists
"""

import pytest
import subprocess
import json
import os
from pathlib import Path
from jsonschema import validate, ValidationError

class TestTestsCommandContract:
    """Contract tests for /tests command API boundary validation"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def tests_command_schema(self, repo_root):
        """Load the contract schema for /tests command"""
        schema_path = repo_root / 'specs' / '001-i-want-to' / 'contracts' / 'tests-command.json'

        if not schema_path.exists():
            pytest.skip(f"Contract schema not found: {schema_path}")

        with open(schema_path) as f:
            contract = json.load(f)

        # Extract the response schema for successful test generation
        return contract['components']['schemas']['TestGenerationResponse']

    @pytest.fixture
    def sample_spec_file(self, tmp_path):
        """Create a sample specification file for testing"""
        spec_content = """# Feature Specification: Sample Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST provide a test command
- **FR-002**: System MUST generate contract tests
- **FR-003**: System MUST generate integration tests

### User Scenarios & Testing *(mandatory)*

#### Primary User Story
As a developer, I want to generate test artifacts from specifications.

#### Acceptance Scenarios
1. **Given** a valid specification, **When** I run /tests, **Then** test artifacts are generated
"""

        spec_file = tmp_path / "spec.md"
        spec_file.write_text(spec_content)
        return spec_file

    def test_tests_command_exists_and_executable(self, repo_root):
        """
        GIVEN: The repository has the tests command implemented
        WHEN: I try to execute the /tests command
        THEN: The command should be available and executable

        NOTE: This test MUST FAIL before /tests command is implemented
        """
        # Check if Claude Code command exists
        claude_tests_cmd = repo_root / '.claude' / 'commands' / 'tests.md'

        # This will fail initially - /tests command doesn't exist yet
        assert claude_tests_cmd.exists(), "/tests command not implemented - implement command first"

        # Verify the command has proper structure
        with open(claude_tests_cmd) as f:
            content = f.read()

        assert 'generate test artifacts' in content.lower(), "Command description missing"
        assert 'tests' in content.lower(), "Tests keyword missing from command"

    def test_tests_command_generates_valid_json_response(self, repo_root, sample_spec_file, tests_command_schema):
        """
        GIVEN: A valid specification file
        WHEN: The /tests command is executed with --json flag
        THEN: Response matches the contract schema

        NOTE: This test MUST FAIL before implementation exists
        """
        # Try to execute the generate-tests.sh script (the underlying implementation)
        generate_tests_script = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'

        if not generate_tests_script.exists():
            pytest.fail("generate-tests.sh script missing - implement infrastructure first")

        # Execute with JSON output
        result = subprocess.run([
            str(generate_tests_script),
            '--json',
            str(sample_spec_file),
            str(sample_spec_file.parent)
        ], capture_output=True, text=True)

        # This should fail initially since full implementation doesn't exist
        if result.returncode != 0:
            pytest.fail(f"Test generation failed (expected initially): {result.stderr}")

        # Parse JSON response
        try:
            response_data = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Invalid JSON response: {result.stdout}")

        # Validate against contract schema
        try:
            validate(instance=response_data, schema=tests_command_schema)
        except ValidationError as e:
            pytest.fail(f"Response doesn't match contract schema: {e}")

    def test_tests_command_handles_missing_specification(self, repo_root):
        """
        GIVEN: A non-existent specification file
        WHEN: The /tests command is executed
        THEN: Returns appropriate error response

        NOTE: This test MUST FAIL before error handling is implemented
        """
        generate_tests_script = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'

        if not generate_tests_script.exists():
            pytest.skip("generate-tests.sh script not yet implemented")

        # Try with non-existent file
        result = subprocess.run([
            str(generate_tests_script),
            '--json',
            '/non/existent/spec.md',
            '/tmp/output'
        ], capture_output=True, text=True)

        # Should return exit code 1 for invalid arguments
        assert result.returncode == 1, "Error handling not implemented - should return exit code 1"

        # Should contain error message
        assert 'not found' in result.stderr.lower(), "Error message missing or incorrect"

    def test_tests_command_validates_specification_quality(self, repo_root, tmp_path):
        """
        GIVEN: A vague specification without functional requirements
        WHEN: The /tests command is executed with --validate flag
        THEN: Returns appropriate error for vague specifications

        NOTE: This test MUST FAIL before validation logic is implemented
        """
        # Create vague spec file
        vague_spec = tmp_path / "vague_spec.md"
        vague_spec.write_text("""# Vague Feature

Do something with users.
""")

        generate_tests_script = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'

        if not generate_tests_script.exists():
            pytest.skip("generate-tests.sh script not yet implemented")

        result = subprocess.run([
            str(generate_tests_script),
            '--validate',
            '--json',
            str(vague_spec),
            str(tmp_path)
        ], capture_output=True, text=True)

        # Should return exit code 2 for specification too vague
        assert result.returncode == 2, "Specification validation not implemented - should detect vague specs"

    def test_tests_command_generates_required_test_types(self, repo_root, sample_spec_file, tmp_path):
        """
        GIVEN: A valid specification
        WHEN: The /tests command generates test artifacts
        THEN: All required test types (contract, integration, unit) are created

        NOTE: This test MUST FAIL before test generation is fully implemented
        """
        generate_tests_script = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'

        if not generate_tests_script.exists():
            pytest.skip("generate-tests.sh script not yet implemented")

        result = subprocess.run([
            str(generate_tests_script),
            str(sample_spec_file),
            str(tmp_path)
        ], capture_output=True, text=True)

        # This will fail initially since test generation isn't fully implemented
        if result.returncode != 0:
            pytest.fail(f"Test generation not implemented: {result.stderr}")

        # Check for test directory structure
        tests_dir = tmp_path / 'tests'
        assert tests_dir.exists(), "Tests directory not created"

        # Check for each test type
        contract_dir = tests_dir / 'contract'
        integration_dir = tests_dir / 'integration'
        unit_dir = tests_dir / 'unit'

        assert contract_dir.exists(), "Contract tests directory not created"
        assert integration_dir.exists(), "Integration tests directory not created"
        assert unit_dir.exists(), "Unit tests directory not created"

        # Check for test files
        contract_files = list(contract_dir.glob('*.py'))
        integration_files = list(integration_dir.glob('*.py'))
        unit_files = list(unit_dir.glob('*.py'))

        assert len(contract_files) > 0, "No contract test files generated"
        assert len(integration_files) > 0, "No integration test files generated"
        assert len(unit_files) > 0, "No unit test files generated"

if __name__ == "__main__":
    pytest.main([__file__])