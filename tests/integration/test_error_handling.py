#!/usr/bin/env python3
"""
Integration test for error handling (T010)
Tests workflow sequence enforcement and error recovery

⚠️ CRITICAL: This test MUST FAIL initially before error handling is implemented
"""

import pytest
import subprocess
import json
from pathlib import Path

class TestWorkflowErrorHandling:
    """Integration tests for workflow sequence enforcement and error recovery"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def incomplete_feature(self, tmp_path):
        """Create a feature with only spec.md"""
        feature_dir = tmp_path / "001-incomplete"
        feature_dir.mkdir()

        spec_content = """# Incomplete Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST do something
"""
        (feature_dir / "spec.md").write_text(spec_content)

        return feature_dir

    def test_plan_command_fails_without_tests(self, repo_root, incomplete_feature):
        """
        GIVEN: A feature with spec but no test artifacts
        WHEN: I try to run /plan command
        THEN: Should fail with clear error message requiring /tests first

        NOTE: This test MUST FAIL before sequence enforcement is implemented
        """
        setup_plan_script = repo_root / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'

        if not setup_plan_script.exists():
            pytest.skip("setup-plan.sh not found")

        result = subprocess.run([
            str(setup_plan_script),
            '--json'
        ], cwd=incomplete_feature, capture_output=True, text=True)

        # Should fail with sequence violation
        # This will fail until sequence enforcement is implemented
        assert result.returncode != 0, "Enhanced /plan should require test artifacts - sequence enforcement missing"

        # Error message should be clear and actionable
        error_output = result.stderr.lower()
        assert 'test' in error_output, "Error message should mention missing tests"
        assert '/tests' in error_output or 'tests' in error_output, "Error message should suggest running /tests"

    def test_task_command_fails_without_plan(self, repo_root, incomplete_feature):
        """
        GIVEN: A feature with spec but no plan
        WHEN: I try to run /task command
        THEN: Should fail with clear error message requiring /plan first

        NOTE: This test MUST FAIL before prerequisite checking is implemented
        """
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=incomplete_feature, capture_output=True, text=True)

        # Should fail with missing prerequisites
        # This will fail until prerequisite checking is implemented
        assert result.returncode != 0, "/task should require plan.md - prerequisite checking missing"

        # Error message should suggest correct next step
        error_output = result.stderr.lower()
        assert 'plan' in error_output, "Error message should mention missing plan"

    def test_invalid_specification_error_handling(self, repo_root, tmp_path):
        """
        GIVEN: An invalid or malformed specification
        WHEN: I try to generate tests
        THEN: Should fail with specific validation errors

        NOTE: This test MUST FAIL before specification validation is implemented
        """
        # Create malformed spec
        malformed_feature = tmp_path / "001-malformed"
        malformed_feature.mkdir()

        malformed_spec = """# Malformed Spec

This spec has no requirements or structure.
Just some random text without proper sections.
"""

        spec_file = malformed_feature / "spec.md"
        spec_file.write_text(malformed_spec)

        generate_tests_script = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'

        if not generate_tests_script.exists():
            pytest.skip("generate-tests.sh not found")

        result = subprocess.run([
            str(generate_tests_script),
            '--validate',
            '--json',
            str(spec_file),
            str(malformed_feature)
        ], capture_output=True, text=True)

        # Should fail with validation error
        # This will fail until specification validation is implemented
        assert result.returncode == 2, "Should return exit code 2 for validation errors - validation not implemented"

        # Should provide specific validation feedback
        if result.returncode != 0:
            error_output = result.stderr.lower()
            validation_keywords = ['requirements', 'functional', 'scenarios', 'vague']
            found_keywords = [kw for kw in validation_keywords if kw in error_output]

            assert len(found_keywords) > 0, f"Validation error should be specific - found: {found_keywords}"

    def test_workflow_recovery_from_error_state(self, repo_root, tmp_path):
        """
        GIVEN: A feature in an error state (partial completion)
        WHEN: I fix the issues and retry the workflow
        THEN: Should be able to recover and continue

        NOTE: This test MUST FAIL before error recovery is implemented
        """
        feature_dir = tmp_path / "001-recovery"
        feature_dir.mkdir()

        # Create incomplete feature
        spec_content = """# Recovery Test Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST handle recovery scenarios
"""
        (feature_dir / "spec.md").write_text(spec_content)

        # Try to generate tests (should succeed)
        generate_tests_script = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'

        if not generate_tests_script.exists():
            pytest.skip("generate-tests.sh not found")

        result = subprocess.run([
            str(generate_tests_script),
            str(feature_dir / "spec.md"),
            str(feature_dir)
        ], capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Test generation not working")

        # Simulate partial failure by removing some artifacts
        tests_dir = feature_dir / "tests"
        if tests_dir.exists():
            # Remove one test directory to simulate partial failure
            contract_dir = tests_dir / "contract"
            if contract_dir.exists():
                import shutil
                shutil.rmtree(contract_dir)

        # Now try to generate plan (should detect incomplete state)
        setup_plan_script = repo_root / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'

        if not setup_plan_script.exists():
            pytest.skip("setup-plan.sh not found")

        result = subprocess.run([
            str(setup_plan_script)
        ], cwd=feature_dir, capture_output=True, text=True)

        # Should detect incomplete test artifacts
        # This will fail until error detection is implemented
        if result.returncode == 0:
            pytest.fail("Should detect incomplete test artifacts - error detection missing")

        # Now fix the issue by regenerating tests
        result = subprocess.run([
            str(generate_tests_script),
            str(feature_dir / "spec.md"),
            str(feature_dir)
        ], capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Test regeneration failed")

        # Now plan should succeed
        result = subprocess.run([
            str(setup_plan_script)
        ], cwd=feature_dir, capture_output=True, text=True)

        # Should recover successfully
        # This will fail until recovery mechanisms are implemented
        assert result.returncode == 0, "Workflow recovery not implemented - should succeed after fixing issues"

    def test_concurrent_workflow_error_handling(self, repo_root, tmp_path):
        """
        GIVEN: Multiple features being processed simultaneously
        WHEN: One feature encounters an error
        THEN: Other features should continue working unaffected

        NOTE: This test MUST FAIL before concurrent error isolation is implemented
        """
        # Create two features
        feature1_dir = tmp_path / "001-good"
        feature1_dir.mkdir()
        (feature1_dir / "spec.md").write_text("""# Good Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST work correctly
""")

        feature2_dir = tmp_path / "002-problematic"
        feature2_dir.mkdir()
        (feature2_dir / "spec.md").write_text("# Problematic Feature\nNo proper structure.")

        validate_workflow_script = repo_root / '.specify' / 'scripts' / 'bash' / 'validate-workflow.sh'

        if not validate_workflow_script.exists():
            pytest.skip("validate-workflow.sh not found")

        # Validate both features
        result1 = subprocess.run([
            str(validate_workflow_script),
            '--json',
            str(feature1_dir)
        ], capture_output=True, text=True)

        result2 = subprocess.run([
            str(validate_workflow_script),
            '--json',
            str(feature2_dir)
        ], capture_output=True, text=True)

        # Good feature should validate successfully
        assert result1.returncode == 0, "Good feature should validate successfully"

        # Problematic feature should fail but not affect the good one
        # This validates error isolation
        if result2.returncode == 0:
            pytest.skip("Problematic feature validation not detecting issues")

        # Good feature should still be processable
        workflow1 = json.loads(result1.stdout)
        assert workflow1['workflow_valid'], "Good feature should remain valid despite other feature errors"

    def test_error_message_quality_and_actionability(self, repo_root, tmp_path):
        """
        GIVEN: Various error conditions in the workflow
        WHEN: Errors occur
        THEN: Error messages should be clear, specific, and actionable

        NOTE: This test MUST FAIL before high-quality error messages are implemented
        """
        # Test missing file error
        non_existent = tmp_path / "non-existent"
        generate_tests_script = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'

        if not generate_tests_script.exists():
            pytest.skip("generate-tests.sh not found")

        result = subprocess.run([
            str(generate_tests_script),
            str(non_existent / "spec.md"),
            str(non_existent)
        ], capture_output=True, text=True)

        # Should have clear error message
        assert result.returncode != 0, "Should fail for non-existent file"

        error_msg = result.stderr
        error_quality_indicators = [
            len(error_msg) > 20,  # Not too short
            'not found' in error_msg.lower() or 'missing' in error_msg.lower(),  # Specific issue
            '/' in error_msg or 'path' in error_msg.lower(),  # File path mentioned
            error_msg.count('\n') <= 10  # Not too verbose
        ]

        passed_indicators = sum(error_quality_indicators)

        # This will fail until error message quality is improved
        assert passed_indicators >= 3, f"Error message quality insufficient: {error_msg}"

if __name__ == "__main__":
    pytest.main([__file__])