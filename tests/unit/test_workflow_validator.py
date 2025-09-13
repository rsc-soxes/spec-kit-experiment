#!/usr/bin/env python3
"""
Unit test for workflow state validation functions (T014)
Tests the validate-workflow.sh utilities and workflow state logic

⚠️ CRITICAL: This test MUST FAIL initially before workflow validation is implemented
"""

import pytest
import subprocess
import json
from pathlib import Path

class TestWorkflowValidator:
    """Unit tests for workflow state validation utility functions"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def validate_workflow_script(self, repo_root):
        """Path to validate-workflow.sh utility script"""
        script_path = repo_root / '.specify' / 'scripts' / 'bash' / 'validate-workflow.sh'
        if not script_path.exists():
            pytest.skip("validate-workflow.sh not found - setup phase incomplete")
        return script_path

    @pytest.fixture
    def spec_only_feature(self, tmp_path):
        """Create feature with only spec.md"""
        feature_dir = tmp_path / "001-spec-only"
        feature_dir.mkdir()

        spec_content = """# Spec Only Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST provide basic functionality
"""
        (feature_dir / "spec.md").write_text(spec_content)
        return feature_dir

    @pytest.fixture
    def complete_feature(self, tmp_path):
        """Create feature with all workflow artifacts"""
        feature_dir = tmp_path / "001-complete"
        feature_dir.mkdir()

        # Create spec
        spec_content = """# Complete Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST work correctly

### User Scenarios & Testing *(mandatory)*

#### Primary User Story
As a user, I want the system to work.
"""
        (feature_dir / "spec.md").write_text(spec_content)

        # Create test artifacts
        tests_dir = feature_dir / "tests"
        tests_dir.mkdir()
        (tests_dir / "contract").mkdir()
        (tests_dir / "integration").mkdir()
        (tests_dir / "unit").mkdir()

        (tests_dir / "contract" / "test_api.py").write_text("# Contract test")
        (tests_dir / "integration" / "test_workflow.py").write_text("# Integration test")
        (tests_dir / "unit" / "test_functions.py").write_text("# Unit test")

        # Create plan
        plan_content = """# Complete Feature Plan

## Technical Context
Python implementation with tests.
"""
        (feature_dir / "plan.md").write_text(plan_content)

        # Create tasks
        tasks_content = """# Complete Feature Tasks

## Implementation Tasks

- [ ] T001: Implement core functionality
- [ ] T002: Add error handling
"""
        (feature_dir / "tasks.md").write_text(tasks_content)

        return feature_dir

    def test_validate_workflow_function_exists(self, validate_workflow_script):
        """
        GIVEN: The validate-workflow.sh script
        WHEN: I check for core validation functions
        THEN: Functions should be defined and available

        NOTE: This test MUST FAIL before validation functions are implemented
        """
        functions_to_check = [
            'validate_workflow_state',
            'check_workflow_phase',
            'get_next_workflow_command'
        ]

        for func_name in functions_to_check:
            result = subprocess.run([
                'bash', '-c', f'source {validate_workflow_script} && declare -f {func_name}'
            ], capture_output=True, text=True)

            # This will fail until workflow validation functions are implemented
            assert result.returncode == 0, f"{func_name} function not defined - implement workflow validation utilities"

    def test_workflow_state_detection_spec_phase(self, validate_workflow_script, spec_only_feature):
        """
        GIVEN: A feature with only spec.md
        WHEN: validate_workflow_state is called
        THEN: Should detect 'spec' phase and suggest next command

        NOTE: This test MUST FAIL before workflow phase detection is implemented
        """
        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && validate_workflow_state "{spec_only_feature}" --json'
        ], capture_output=True, text=True)

        # This will fail until phase detection is implemented
        assert result.returncode == 0, f"Workflow state validation failed: {result.stderr}"

        # Parse JSON output
        try:
            state = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Invalid JSON output: {result.stdout}")

        # Should detect spec phase
        assert state.get('current_phase') == 'spec', f"Current phase not detected correctly: {state}"
        assert state.get('next_phase') == 'tests', f"Next phase not determined correctly: {state}"
        assert '/tests' in state.get('next_command', ''), f"Next command not suggested correctly: {state}"

    def test_workflow_state_detection_tests_phase(self, validate_workflow_script, tmp_path):
        """
        GIVEN: A feature with spec.md and test artifacts
        WHEN: validate_workflow_state is called
        THEN: Should detect 'tests' phase and suggest /plan

        NOTE: This test MUST FAIL before tests phase detection is implemented
        """
        feature_dir = tmp_path / "001-tests-phase"
        feature_dir.mkdir()

        # Create spec with requirements
        spec_content = """# Tests Phase Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST handle tests phase
"""
        (feature_dir / "spec.md").write_text(spec_content)

        # Create test artifacts
        tests_dir = feature_dir / "tests"
        tests_dir.mkdir()
        (tests_dir / "contract").mkdir()
        (tests_dir / "integration").mkdir()
        (tests_dir / "unit").mkdir()

        # Add some test files
        (tests_dir / "contract" / "test_api.py").write_text("# Test")
        (tests_dir / "unit" / "test_logic.py").write_text("# Test")

        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && validate_workflow_state "{feature_dir}" --json'
        ], capture_output=True, text=True)

        # This will fail until tests phase detection is implemented
        assert result.returncode == 0, f"Tests phase validation failed: {result.stderr}"

        state = json.loads(result.stdout)
        assert state.get('current_phase') == 'tests', f"Tests phase not detected: {state}"
        assert state.get('next_phase') == 'plan', f"Next phase after tests not correct: {state}"
        assert '/plan' in state.get('next_command', ''), f"Plan command not suggested: {state}"

    def test_workflow_state_detection_complete_phase(self, validate_workflow_script, complete_feature):
        """
        GIVEN: A feature with all artifacts (spec, tests, plan, tasks)
        WHEN: validate_workflow_state is called
        THEN: Should detect 'ready' phase and suggest implementation

        NOTE: This test MUST FAIL before complete workflow detection is implemented
        """
        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && validate_workflow_state "{complete_feature}" --json'
        ], capture_output=True, text=True)

        # This will fail until complete workflow detection is implemented
        assert result.returncode == 0, f"Complete workflow validation failed: {result.stderr}"

        state = json.loads(result.stdout)
        assert state.get('current_phase') == 'ready', f"Ready phase not detected: {state}"
        assert state.get('workflow_valid') is True, f"Complete workflow not marked valid: {state}"

        # Should list all completed phases
        completed_phases = state.get('completed_phases', [])
        expected_phases = ['spec', 'tests', 'plan', 'task']

        for phase in expected_phases:
            assert phase in completed_phases, f"Phase {phase} not in completed phases: {completed_phases}"

    def test_workflow_validation_with_missing_files(self, validate_workflow_script, tmp_path):
        """
        GIVEN: A feature directory with missing critical files
        WHEN: validate_workflow_state is called
        THEN: Should detect missing files and report specific issues

        NOTE: This test MUST FAIL before missing file detection is implemented
        """
        # Create feature with missing spec
        incomplete_dir = tmp_path / "001-incomplete"
        incomplete_dir.mkdir()

        # No spec.md file created

        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && validate_workflow_state "{incomplete_dir}" --json'
        ], capture_output=True, text=True)

        # This will fail until missing file detection is implemented
        assert result.returncode != 0, "Should detect missing spec.md - missing file validation not implemented"

        # Error should be specific
        error_msg = result.stderr.lower()
        assert 'spec.md' in error_msg, f"Missing spec.md not detected in error: {result.stderr}"

    def test_workflow_prerequisite_checking(self, validate_workflow_script, spec_only_feature):
        """
        GIVEN: A feature in specific workflow phase
        WHEN: check_workflow_phase function is called with phase requirements
        THEN: Should validate prerequisites correctly

        NOTE: This test MUST FAIL before prerequisite checking is implemented
        """
        # Test that spec phase allows /tests
        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && check_workflow_phase "{spec_only_feature}" tests'
        ], capture_output=True, text=True)

        # This will fail until prerequisite checking is implemented
        assert result.returncode == 0, "Should allow /tests after spec phase - prerequisite checking not implemented"

        # Test that spec phase blocks /plan
        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && check_workflow_phase "{spec_only_feature}" plan'
        ], capture_output=True, text=True)

        # Should block /plan without tests
        assert result.returncode != 0, "Should block /plan without tests phase - prerequisite enforcement missing"

    def test_workflow_command_suggestions(self, validate_workflow_script, spec_only_feature):
        """
        GIVEN: A feature in any workflow phase
        WHEN: get_next_workflow_command is called
        THEN: Should suggest appropriate next command

        NOTE: This test MUST FAIL before command suggestion logic is implemented
        """
        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && get_next_workflow_command "{spec_only_feature}"'
        ], capture_output=True, text=True)

        # This will fail until command suggestion is implemented
        assert result.returncode == 0, f"Command suggestion failed: {result.stderr}"

        suggestion = result.stdout.strip()
        assert '/tests' in suggestion, f"Should suggest /tests for spec-only feature: {suggestion}"

    def test_workflow_validation_with_legacy_features(self, validate_workflow_script, tmp_path):
        """
        GIVEN: A legacy feature without functional requirements structure
        WHEN: validate_workflow_state is called
        THEN: Should recognize legacy format and suggest appropriate workflow

        NOTE: This test MUST FAIL before legacy workflow recognition is implemented
        """
        legacy_dir = tmp_path / "001-legacy"
        legacy_dir.mkdir()

        # Create old-style spec without mandatory sections
        legacy_spec = """# Legacy Feature

This is a simple feature description without proper structure.

## Description
Just do something useful.
"""
        (legacy_dir / "spec.md").write_text(legacy_spec)

        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && validate_workflow_state "{legacy_dir}" --json'
        ], capture_output=True, text=True)

        # This will fail until legacy recognition is implemented
        assert result.returncode == 0, f"Legacy workflow validation failed: {result.stderr}"

        state = json.loads(result.stdout)

        # Should recognize as legacy workflow
        assert 'legacy' in state.get('workflow_type', ''), f"Legacy workflow not detected: {state}"
        assert state.get('workflow_valid') is True, "Legacy workflow should be valid"

        # Should suggest legacy-compatible next step (probably /plan directly)
        next_command = state.get('next_command', '')
        assert '/plan' in next_command or '/tests' in next_command, \
            f"Legacy workflow should suggest valid next step: {next_command}"

    def test_workflow_json_output_schema(self, validate_workflow_script, complete_feature):
        """
        GIVEN: Any feature directory
        WHEN: validate_workflow_state is called with --json
        THEN: Should output well-formed JSON with required schema

        NOTE: This test MUST FAIL before JSON schema compliance is implemented
        """
        result = subprocess.run([
            'bash', '-c',
            f'source {validate_workflow_script} && validate_workflow_state "{complete_feature}" --json'
        ], capture_output=True, text=True)

        assert result.returncode == 0, f"JSON output generation failed: {result.stderr}"

        # Parse and validate JSON structure
        try:
            state = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Invalid JSON output: {result.stdout}")

        # Required fields in JSON output
        required_fields = [
            'workflow_valid',
            'current_phase',
            'next_phase',
            'next_command',
            'completed_phases',
            'workflow_type'
        ]

        # This will fail until JSON schema is implemented
        for field in required_fields:
            assert field in state, f"Required field '{field}' missing from JSON output"

        # Validate field types
        assert isinstance(state['workflow_valid'], bool), "workflow_valid should be boolean"
        assert isinstance(state['completed_phases'], list), "completed_phases should be list"

    def test_workflow_validation_performance(self, validate_workflow_script, tmp_path):
        """
        GIVEN: Multiple feature directories to validate
        WHEN: validate_workflow_state processes them
        THEN: Should complete within reasonable time

        NOTE: This test MUST FAIL before performance optimization is implemented
        """
        # Create multiple feature directories
        feature_dirs = []
        for i in range(20):
            feature_dir = tmp_path / f"00{i:02d}-perf-test"
            feature_dir.mkdir()

            spec_content = f"""# Performance Test Feature {i}

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST handle feature {i}
"""
            (feature_dir / "spec.md").write_text(spec_content)

            # Some features have tests
            if i % 3 == 0:
                tests_dir = feature_dir / "tests"
                tests_dir.mkdir()
                (tests_dir / "unit").mkdir()
                (tests_dir / "unit" / "test.py").write_text("# Test")

            feature_dirs.append(feature_dir)

        import time
        start_time = time.time()

        # Validate all features
        for feature_dir in feature_dirs:
            result = subprocess.run([
                'bash', '-c',
                f'source {validate_workflow_script} && validate_workflow_state "{feature_dir}" --json'
            ], capture_output=True, text=True, timeout=10)

            # This will fail until validation works
            assert result.returncode == 0, f"Performance test validation failed for {feature_dir}: {result.stderr}"

        end_time = time.time()
        duration = end_time - start_time

        # Should complete reasonably quickly (less than 5 seconds for 20 features)
        assert duration < 5.0, f"Workflow validation too slow: {duration:.2f}s for 20 features - optimize performance"

if __name__ == "__main__":
    pytest.main([__file__])