#!/usr/bin/env python3
"""
Contract test for enhanced /task command (T007)
This test validates JSON schema from contracts/enhanced-task-command.json

⚠️ CRITICAL: This test MUST FAIL initially before implementation exists
"""

import pytest
import subprocess
import json
import os
from pathlib import Path
from jsonschema import validate, ValidationError

class TestEnhancedTaskCommandContract:
    """Contract tests for enhanced /task command with test requirements"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def enhanced_task_schema(self, repo_root):
        """Load the contract schema for enhanced /task command"""
        schema_path = repo_root / 'specs' / '001-i-want-to' / 'contracts' / 'enhanced-task-command.json'

        if not schema_path.exists():
            pytest.skip(f"Contract schema not found: {schema_path}")

        with open(schema_path) as f:
            contract = json.load(f)

        return contract['components']['schemas']['TaskGenerationResponse']

    @pytest.fixture
    def feature_with_plan_and_tests(self, tmp_path):
        """Create a feature directory with spec, tests, and plan artifacts"""
        feature_dir = tmp_path / "001-complete-feature"
        feature_dir.mkdir()

        # Create spec file
        (feature_dir / "spec.md").write_text("""# Feature Specification: Complete Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST handle user authentication
- **FR-002**: System MUST validate input data
- **FR-003**: System MUST store user preferences
""")

        # Create test artifacts
        (feature_dir / "tests.md").write_text("# Generated Test Artifacts")
        tests_dir = feature_dir / "tests"
        tests_dir.mkdir()
        (tests_dir / "contract").mkdir()
        (tests_dir / "integration").mkdir()
        (tests_dir / "unit").mkdir()

        # Create mock test files
        (tests_dir / "contract" / "test_auth.py").write_text("# Contract tests")
        (tests_dir / "integration" / "test_workflow.py").write_text("# Integration tests")
        (tests_dir / "unit" / "test_validation.py").write_text("# Unit tests")

        # Create plan file
        (feature_dir / "plan.md").write_text("""# Implementation Plan

## Technical Context
**Language/Version**: Python 3.11
**Testing**: pytest

## Design
Implementation includes authentication, validation, and storage components.
""")

        return feature_dir

    def test_enhanced_task_command_exists_and_processes_tests(self, repo_root):
        """
        GIVEN: The repository has the enhanced /task command
        WHEN: I examine the /task command implementation
        THEN: It should process test artifacts and attach test requirements

        NOTE: This test MUST FAIL before /task enhancement is implemented
        """
        claude_task_cmd = repo_root / '.claude' / 'commands' / 'tasks.md'

        # This will fail initially - enhanced /task command doesn't exist yet
        assert claude_task_cmd.exists(), "/task command not found - implement enhanced command first"

        with open(claude_task_cmd) as f:
            content = f.read()

        # Check for test integration keywords
        test_keywords = ['test requirements', 'test validation', 'test mappings', 'test artifacts']
        found_keywords = [keyword for keyword in test_keywords if keyword in content.lower()]

        assert len(found_keywords) > 0, f"Enhanced /task command missing test integration - found: {found_keywords}"

    def test_enhanced_task_validates_plan_exists(self, repo_root, tmp_path):
        """
        GIVEN: A feature directory without plan.md
        WHEN: The enhanced /task command is executed
        THEN: Should return error indicating /plan must be run first

        NOTE: This test MUST FAIL before prerequisite validation is implemented
        """
        # Create feature without plan
        feature_dir = tmp_path / "001-no-plan"
        feature_dir.mkdir()
        (feature_dir / "spec.md").write_text("# Feature without plan")

        # Try to use check-task-prerequisites.sh (underlying implementation)
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh script not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=feature_dir, capture_output=True, text=True)

        # Should detect missing plan - this will fail initially
        assert result.returncode != 0 or 'plan' in result.stderr.lower(), \
            "Enhanced /task should validate plan exists first"

    def test_enhanced_task_generates_tasks_with_test_mappings(self, repo_root, feature_with_plan_and_tests):
        """
        GIVEN: A feature directory with plan and test artifacts
        WHEN: The enhanced /task command generates implementation tasks
        THEN: Tasks should include specific test file paths and validation criteria

        NOTE: This test MUST FAIL before test-to-task mapping is implemented
        """
        # This simulates what the enhanced /task command should produce
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=feature_with_plan_and_tests, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.fail(f"Prerequisites check failed: {result.stderr}")

        # Check if tasks.md was created with test mappings
        tasks_file = feature_with_plan_and_tests / "tasks.md"

        # This will fail until enhanced task generation is implemented
        if not tasks_file.exists():
            pytest.fail("tasks.md not generated - implement enhanced task generation with test mappings")

        with open(tasks_file) as f:
            tasks_content = f.read()

        # Tasks should reference test files
        test_file_references = [
            'tests/contract/test_auth.py',
            'tests/integration/test_workflow.py',
            'tests/unit/test_validation.py'
        ]

        found_references = [ref for ref in test_file_references if ref in tasks_content]

        assert len(found_references) > 0, \
            f"Enhanced tasks missing test file references - found: {found_references}"

    def test_enhanced_task_includes_test_validation_criteria(self, repo_root, feature_with_plan_and_tests):
        """
        GIVEN: A feature with test artifacts and plan
        WHEN: Enhanced /task generates tasks
        THEN: Each task should include specific test validation criteria

        NOTE: This test MUST FAIL before test validation criteria are implemented
        """
        # Mock what enhanced /task JSON response should contain
        expected_task_test_mapping = {
            "task_id": "T001",
            "task_description": "Implement authentication service",
            "test_file_paths": [
                "tests/contract/test_auth.py",
                "tests/unit/test_auth_service.py"
            ],
            "validation_criteria": [
                "All authentication unit tests pass",
                "Authentication contract tests validate successfully"
            ],
            "blocking_tests": [
                "tests/unit/test_auth_service.py::test_authenticate_user"
            ]
        }

        # This will fail until enhanced /task implements test mappings
        assert False, "Enhanced /task with test validation criteria not implemented"

    def test_enhanced_task_marks_parallel_tasks_correctly(self, repo_root, feature_with_plan_and_tests):
        """
        GIVEN: A feature with independent test files
        WHEN: Enhanced /task generates tasks
        THEN: Tasks working on different files should be marked [P] for parallel execution

        NOTE: This test MUST FAIL before parallel task analysis is implemented
        """
        # Tasks operating on different files should be marked as parallel
        # This logic needs to be implemented in the enhanced /task command

        # Expected parallel task identification:
        # - tests/contract/test_auth.py -> can be parallel with other contract tests
        # - tests/integration/test_workflow.py -> can be parallel if independent
        # - Implementation files in different modules -> can be parallel

        assert False, "Parallel task identification for test-enhanced tasks not implemented"

    def test_enhanced_task_enforces_tdd_order(self, repo_root, feature_with_plan_and_tests):
        """
        GIVEN: A feature with test artifacts and implementation plan
        WHEN: Enhanced /task generates task ordering
        THEN: Test tasks should come before implementation tasks (TDD order)

        NOTE: This test MUST FAIL before TDD ordering is implemented
        """
        # Expected task ordering:
        # 1. Setup tasks
        # 2. Test tasks (marked as must fail initially)
        # 3. Implementation tasks (to make tests pass)
        # 4. Integration and polish tasks

        assert False, "TDD ordering in enhanced task generation not implemented"

    def test_enhanced_task_handles_missing_test_artifacts(self, repo_root, tmp_path):
        """
        GIVEN: A feature with plan but no test artifacts
        WHEN: Enhanced /task command is executed
        THEN: Returns structured error response matching contract schema

        NOTE: This test MUST FAIL before missing test artifact handling is implemented
        """
        feature_dir = tmp_path / "001-plan-only"
        feature_dir.mkdir()
        (feature_dir / "spec.md").write_text("# Feature with plan only")
        (feature_dir / "plan.md").write_text("# Implementation plan without tests")

        # Should return error according to contract schema
        expected_error_structure = {
            "error": "PLAN_ARTIFACTS_MISSING",
            "message": "Implementation plan not found. Run /plan command first.",
            "details": {
                "missing_files": ["plan.md", "data-model.md"],
                "required_command": "/plan",
                "workflow_state": "tests_complete"
            }
        }

        # This will fail until proper error handling is implemented
        assert False, "Enhanced /task error handling for missing test artifacts not implemented"

if __name__ == "__main__":
    pytest.main([__file__])