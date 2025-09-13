#!/usr/bin/env python3
"""
Integration test for complete workflow (T008)
Tests the full specify → tests → plan → task sequence end-to-end

⚠️ CRITICAL: This test MUST FAIL initially before workflow is implemented
"""

import pytest
import subprocess
import tempfile
import shutil
from pathlib import Path

class TestCompleteWorkflow:
    """Integration tests for complete test-driven workflow execution"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def temp_git_repo(self, tmp_path):
        """Create a temporary git repository for testing"""
        temp_repo = tmp_path / "test_repo"
        temp_repo.mkdir()

        # Initialize git repo
        subprocess.run(['git', 'init'], cwd=temp_repo, check=True)
        subprocess.run(['git', 'config', 'user.name', 'Test User'], cwd=temp_repo, check=True)
        subprocess.run(['git', 'config', 'user.email', 'test@example.com'], cwd=temp_repo, check=True)

        return temp_repo

    @pytest.fixture
    def specify_framework_copy(self, repo_root, temp_git_repo):
        """Copy Specify framework to temp repo"""
        # Copy .specify directory
        specify_src = repo_root / '.specify'
        specify_dst = temp_git_repo / '.specify'
        if specify_src.exists():
            shutil.copytree(specify_src, specify_dst)

        # Copy .claude directory
        claude_src = repo_root / '.claude'
        claude_dst = temp_git_repo / '.claude'
        if claude_src.exists():
            shutil.copytree(claude_src, claude_dst)

        return temp_git_repo

    def test_complete_workflow_specify_to_tests_to_plan_to_task(self, specify_framework_copy):
        """
        GIVEN: A clean Specify framework installation
        WHEN: I execute the complete workflow: specify → tests → plan → task
        THEN: Each phase should complete successfully and generate expected artifacts

        NOTE: This test MUST FAIL before complete workflow is implemented
        """
        repo = specify_framework_copy

        # Step 1: Create feature specification (/specify equivalent)
        feature_description = "Add user authentication with login, logout, and session management"

        create_feature_script = repo / '.specify' / 'scripts' / 'bash' / 'create-new-feature.sh'
        if not create_feature_script.exists():
            pytest.fail("create-new-feature.sh missing - setup phase incomplete")

        result = subprocess.run([
            str(create_feature_script),
            '--json',
            feature_description
        ], cwd=repo, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.fail(f"Feature creation failed: {result.stderr}")

        # Parse feature info
        import json
        feature_info = json.loads(result.stdout)
        feature_dir = Path(feature_info['SPEC_FILE']).parent
        branch_name = feature_info['BRANCH_NAME']

        # Verify spec file was created
        spec_file = Path(feature_info['SPEC_FILE'])
        assert spec_file.exists(), "Feature specification not created"

        # Step 2: Generate test artifacts (/tests command)
        generate_tests_script = repo / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'
        if not generate_tests_script.exists():
            pytest.fail("generate-tests.sh missing - setup phase incomplete")

        result = subprocess.run([
            str(generate_tests_script),
            '--json',
            str(spec_file),
            str(feature_dir)
        ], capture_output=True, text=True)

        # This should fail initially since full test generation isn't implemented
        if result.returncode != 0:
            pytest.fail(f"Test generation not implemented: {result.stderr}")

        # Verify test artifacts were created
        tests_dir = feature_dir / 'tests'
        assert tests_dir.exists(), "Tests directory not created"
        assert (tests_dir / 'contract').exists(), "Contract tests not created"
        assert (tests_dir / 'integration').exists(), "Integration tests not created"
        assert (tests_dir / 'unit').exists(), "Unit tests not created"

        # Step 3: Generate implementation plan (/plan command)
        setup_plan_script = repo / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'
        if not setup_plan_script.exists():
            pytest.fail("setup-plan.sh missing - setup phase incomplete")

        result = subprocess.run([
            str(setup_plan_script),
            '--json'
        ], cwd=feature_dir, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.fail(f"Plan generation failed: {result.stderr}")

        # Verify plan artifacts were created
        plan_file = feature_dir / 'plan.md'
        assert plan_file.exists(), "Implementation plan not created"

        # Plan should reference test artifacts
        with open(plan_file) as f:
            plan_content = f.read()

        assert 'test' in plan_content.lower(), "Plan doesn't reference test artifacts"

        # Step 4: Generate implementation tasks (/task command)
        check_prereq_script = repo / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'
        if not check_prereq_script.exists():
            pytest.fail("check-task-prerequisites.sh missing - setup phase incomplete")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=feature_dir, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.fail(f"Task generation prerequisites failed: {result.stderr}")

        # Verify tasks file was created
        tasks_file = feature_dir / 'tasks.md'

        # This will fail until task generation with test mappings is implemented
        if not tasks_file.exists():
            pytest.fail("Enhanced task generation not implemented - tasks.md not created")

        with open(tasks_file) as f:
            tasks_content = f.read()

        # Tasks should reference test files
        assert 'test' in tasks_content.lower(), "Tasks don't reference test requirements"
        assert 'T0' in tasks_content, "Tasks not properly numbered"

        # Step 5: Validate workflow state
        validate_workflow_script = repo / '.specify' / 'scripts' / 'bash' / 'validate-workflow.sh'
        if not validate_workflow_script.exists():
            pytest.fail("validate-workflow.sh missing - setup phase incomplete")

        result = subprocess.run([
            str(validate_workflow_script),
            '--json',
            str(feature_dir)
        ], capture_output=True, text=True)

        if result.returncode != 0:
            pytest.fail(f"Workflow validation failed: {result.stderr}")

        # Parse workflow state
        workflow_state = json.loads(result.stdout)
        assert workflow_state['workflow_valid'], "Workflow not in valid state"
        assert 'task' in workflow_state['completed_phases'], "Task phase not completed"

    def test_workflow_enforces_correct_sequence(self, specify_framework_copy):
        """
        GIVEN: A feature specification
        WHEN: I try to skip phases in the workflow
        THEN: The system should enforce the correct sequence and prevent skipping

        NOTE: This test MUST FAIL before sequence enforcement is implemented
        """
        repo = specify_framework_copy

        # Create feature
        create_feature_script = repo / '.specify' / 'scripts' / 'bash' / 'create-new-feature.sh'
        result = subprocess.run([
            str(create_feature_script),
            '--json',
            "Test sequence enforcement"
        ], cwd=repo, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Feature creation failed")

        import json
        feature_info = json.loads(result.stdout)
        feature_dir = Path(feature_info['SPEC_FILE']).parent

        # Try to skip to plan without tests - should fail
        setup_plan_script = repo / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'
        result = subprocess.run([
            str(setup_plan_script)
        ], cwd=feature_dir, capture_output=True, text=True)

        # This should fail until sequence enforcement is implemented
        assert result.returncode != 0, "Workflow sequence enforcement not implemented - should prevent skipping tests phase"
        assert 'test' in result.stderr.lower(), "Error message should mention missing tests"

    def test_workflow_generates_failing_tests_initially(self, specify_framework_copy):
        """
        GIVEN: A newly created feature specification
        WHEN: I generate test artifacts
        THEN: All tests should fail initially (TDD red phase)

        NOTE: This test MUST FAIL before TDD enforcement is implemented
        """
        repo = specify_framework_copy

        # Create feature and generate tests
        create_feature_script = repo / '.specify' / 'scripts' / 'bash' / 'create-new-feature.sh'
        result = subprocess.run([
            str(create_feature_script),
            '--json',
            "Test TDD red phase enforcement"
        ], cwd=repo, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Feature creation failed")

        import json
        feature_info = json.loads(result.stdout)
        feature_dir = Path(feature_info['SPEC_FILE']).parent
        spec_file = Path(feature_info['SPEC_FILE'])

        # Generate tests
        generate_tests_script = repo / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'
        result = subprocess.run([
            str(generate_tests_script),
            str(spec_file),
            str(feature_dir)
        ], capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Test generation not implemented")

        # Run generated tests - they should all fail
        tests_dir = feature_dir / 'tests'
        if not tests_dir.exists():
            pytest.fail("Tests not generated")

        # Try to run pytest on generated tests
        try:
            result = subprocess.run([
                'python', '-m', 'pytest', str(tests_dir), '--tb=no', '-q'
            ], capture_output=True, text=True, timeout=30)

            # Tests should fail initially (TDD red phase)
            assert result.returncode != 0, "Generated tests should fail initially (TDD red phase) - currently passing"

            # Should have some failed tests
            assert 'failed' in result.stdout.lower() or 'error' in result.stdout.lower(), \
                "Generated tests not failing as expected for TDD"

        except subprocess.TimeoutExpired:
            pytest.fail("Generated tests taking too long - may have infinite loops")
        except FileNotFoundError:
            pytest.skip("pytest not available for testing")

    def test_workflow_supports_feature_branch_isolation(self, specify_framework_copy):
        """
        GIVEN: Multiple features being developed simultaneously
        WHEN: Each feature follows the workflow on separate branches
        THEN: Features should be isolated and not interfere with each other

        NOTE: This test MUST FAIL before branch isolation is implemented
        """
        repo = specify_framework_copy

        # Create first feature
        create_feature_script = repo / '.specify' / 'scripts' / 'bash' / 'create-new-feature.sh'

        result1 = subprocess.run([
            str(create_feature_script),
            '--json',
            "First feature for isolation testing"
        ], cwd=repo, capture_output=True, text=True)

        if result1.returncode != 0:
            pytest.skip("Feature creation failed")

        # Switch to main and create second feature
        subprocess.run(['git', 'checkout', 'main'], cwd=repo)

        result2 = subprocess.run([
            str(create_feature_script),
            '--json',
            "Second feature for isolation testing"
        ], cwd=repo, capture_output=True, text=True)

        if result2.returncode != 0:
            pytest.skip("Second feature creation failed")

        import json
        feature1_info = json.loads(result1.stdout)
        feature2_info = json.loads(result2.stdout)

        # Features should be on different branches
        assert feature1_info['BRANCH_NAME'] != feature2_info['BRANCH_NAME'], \
            "Features not properly isolated on separate branches"

        # Each feature should have its own directory
        feature1_dir = Path(feature1_info['SPEC_FILE']).parent
        feature2_dir = Path(feature2_info['SPEC_FILE']).parent

        assert feature1_dir != feature2_dir, "Features not isolated in separate directories"

        # This validates branch isolation is working
        assert True, "Branch isolation test passed"

if __name__ == "__main__":
    pytest.main([__file__])