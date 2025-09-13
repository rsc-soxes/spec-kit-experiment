#!/usr/bin/env python3
"""
Contract test for enhanced /plan command (T006)
This test validates JSON schema from contracts/enhanced-plan-command.json

⚠️ CRITICAL: This test MUST FAIL initially before implementation exists
"""

import pytest
import subprocess
import json
import os
from pathlib import Path
from jsonschema import validate, ValidationError

class TestEnhancedPlanCommandContract:
    """Contract tests for enhanced /plan command with test integration"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def enhanced_plan_schema(self, repo_root):
        """Load the contract schema for enhanced /plan command"""
        schema_path = repo_root / 'specs' / '001-i-want-to' / 'contracts' / 'enhanced-plan-command.json'

        if not schema_path.exists():
            pytest.skip(f"Contract schema not found: {schema_path}")

        with open(schema_path) as f:
            contract = json.load(f)

        return contract['components']['schemas']['PlanGenerationResponse']

    @pytest.fixture
    def feature_with_tests(self, tmp_path):
        """Create a feature directory with spec and test artifacts"""
        feature_dir = tmp_path / "001-test-feature"
        feature_dir.mkdir()

        # Create spec file
        spec_content = """# Feature Specification: Test Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST handle user input
- **FR-002**: System MUST validate data
"""
        (feature_dir / "spec.md").write_text(spec_content)

        # Create mock test artifacts
        (feature_dir / "tests.md").write_text("# Generated Test Artifacts")
        tests_dir = feature_dir / "tests"
        tests_dir.mkdir()
        (tests_dir / "contract").mkdir()
        (tests_dir / "integration").mkdir()
        (tests_dir / "unit").mkdir()

        return feature_dir

    def test_enhanced_plan_command_exists_and_references_tests(self, repo_root):
        """
        GIVEN: The repository has the enhanced /plan command
        WHEN: I examine the /plan command implementation
        THEN: It should reference test artifacts and integration

        NOTE: This test MUST FAIL before /plan enhancement is implemented
        """
        claude_plan_cmd = repo_root / '.claude' / 'commands' / 'plan.md'

        # This will fail initially - enhanced /plan command doesn't exist yet
        assert claude_plan_cmd.exists(), "/plan command not found - implement enhanced command first"

        with open(claude_plan_cmd) as f:
            content = f.read()

        # Check for test integration keywords
        test_keywords = ['test artifacts', 'test integration', 'tests phase', 'test requirements']
        found_keywords = [keyword for keyword in test_keywords if keyword in content.lower()]

        assert len(found_keywords) > 0, f"Enhanced /plan command missing test integration - found: {found_keywords}"

    def test_enhanced_plan_validates_test_artifacts_exist(self, repo_root, tmp_path):
        """
        GIVEN: A feature directory without test artifacts
        WHEN: The enhanced /plan command is executed
        THEN: Should return error indicating tests must be generated first

        NOTE: This test MUST FAIL before prerequisite validation is implemented
        """
        # Create feature without tests
        feature_dir = tmp_path / "001-no-tests"
        feature_dir.mkdir()
        (feature_dir / "spec.md").write_text("# Feature without tests")

        # Try to use setup-plan.sh (underlying implementation)
        setup_plan_script = repo_root / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'

        if not setup_plan_script.exists():
            pytest.skip("setup-plan.sh script not found")

        # Change to feature directory and run
        result = subprocess.run([
            str(setup_plan_script),
            '--json'
        ], cwd=feature_dir, capture_output=True, text=True)

        # Should detect missing tests - this will fail initially
        assert result.returncode != 0 or 'test' in result.stderr.lower(), \
            "Enhanced /plan should validate test artifacts exist first"

    def test_enhanced_plan_incorporates_test_artifacts(self, repo_root, feature_with_tests):
        """
        GIVEN: A feature directory with test artifacts
        WHEN: The enhanced /plan command generates an implementation plan
        THEN: The plan should reference and incorporate test files

        NOTE: This test MUST FAIL before test integration is implemented
        """
        setup_plan_script = repo_root / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'

        if not setup_plan_script.exists():
            pytest.skip("setup-plan.sh script not found")

        # Execute plan generation
        result = subprocess.run([
            str(setup_plan_script),
            '--json'
        ], cwd=feature_with_tests, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.fail(f"Plan generation failed: {result.stderr}")

        # Check if plan.md was created and references tests
        plan_file = feature_with_tests / "plan.md"
        if not plan_file.exists():
            pytest.fail("plan.md not generated - implement enhanced plan generation")

        with open(plan_file) as f:
            plan_content = f.read()

        # Plan should reference test artifacts
        test_references = [
            'test', 'contract', 'integration', 'unit',
            'failing tests', 'tdd', 'red-green'
        ]

        found_references = [ref for ref in test_references if ref in plan_content.lower()]

        assert len(found_references) >= 3, \
            f"Enhanced plan missing test references - found only: {found_references}"

    def test_enhanced_plan_generates_test_integration_metadata(self, repo_root, feature_with_tests):
        """
        GIVEN: A feature with test artifacts
        WHEN: Enhanced /plan generates implementation plan
        THEN: Plan includes test integration metadata and phase mappings

        NOTE: This test MUST FAIL before test integration metadata is implemented
        """
        # This test validates the contract schema requirements
        setup_plan_script = repo_root / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'

        if not setup_plan_script.exists():
            pytest.skip("setup-plan.sh not implemented")

        # Mock JSON response structure that enhanced /plan should generate
        expected_structure = {
            "success": True,
            "plan_file_path": str(feature_with_tests / "plan.md"),
            "test_integration": {
                "referenced_tests": [],
                "test_phases": [],
                "coverage_mapping": {}
            }
        }

        # This assertion will fail until enhanced /plan generates proper JSON responses
        assert False, "Enhanced /plan JSON response with test integration not implemented"

    def test_enhanced_plan_handles_missing_test_artifacts_gracefully(self, repo_root, tmp_path):
        """
        GIVEN: A feature directory without proper test artifacts
        WHEN: Enhanced /plan command is executed
        THEN: Returns structured error response matching contract schema

        NOTE: This test MUST FAIL before graceful error handling is implemented
        """
        feature_dir = tmp_path / "001-incomplete"
        feature_dir.mkdir()
        (feature_dir / "spec.md").write_text("# Incomplete feature")

        # Should return proper error response according to contract
        expected_error_structure = {
            "error": "TEST_ARTIFACTS_MISSING",
            "message": "Test artifacts not found. Run /tests command first.",
            "details": {
                "missing_files": ["tests.md", "tests/contract/"],
                "required_command": "/tests",
                "workflow_state": "specify_complete"
            }
        }

        # This will fail until proper error responses are implemented
        assert False, "Enhanced /plan graceful error handling not implemented - implement structured error responses"

    def test_enhanced_plan_preserves_backward_compatibility(self, repo_root, tmp_path):
        """
        GIVEN: An old-style feature without test artifacts
        WHEN: Enhanced /plan is used in compatibility mode
        THEN: Should still generate basic plan without test integration

        NOTE: This test MUST FAIL before backward compatibility is implemented
        """
        # Create old-style feature
        feature_dir = tmp_path / "001-legacy"
        feature_dir.mkdir()
        (feature_dir / "spec.md").write_text("""# Legacy Feature

No test artifacts, should work in compatibility mode.
""")

        # Enhanced /plan should handle legacy features gracefully
        # This will fail until backward compatibility is implemented
        assert False, "Backward compatibility for enhanced /plan not implemented"

if __name__ == "__main__":
    pytest.main([__file__])