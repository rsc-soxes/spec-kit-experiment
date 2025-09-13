#!/usr/bin/env python3
"""
Integration test for backward compatibility (T009)
Tests that existing specifications work with enhanced workflow

⚠️ CRITICAL: This test MUST FAIL initially before compatibility is implemented
"""

import pytest
import subprocess
import json
from pathlib import Path

class TestBackwardCompatibility:
    """Integration tests for backward compatibility with existing specifications"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def legacy_feature_spec(self, tmp_path):
        """Create a legacy-style feature specification without test artifacts"""
        feature_dir = tmp_path / "001-legacy-feature"
        feature_dir.mkdir()

        # Create minimal legacy spec
        legacy_spec_content = """# Feature Specification: Legacy Feature

This is a legacy feature created before the test-driven workflow.

## Basic Requirements
- Add help command
- Show usage information
- Exit cleanly

## Simple Description
Create a help command that shows usage information when requested.
"""

        spec_file = feature_dir / "spec.md"
        spec_file.write_text(legacy_spec_content)

        return feature_dir

    def test_legacy_specs_work_with_enhanced_plan(self, repo_root, legacy_feature_spec):
        """
        GIVEN: A legacy specification without functional requirements or test artifacts
        WHEN: I run the enhanced /plan command
        THEN: Should generate a basic plan without requiring test artifacts

        NOTE: This test MUST FAIL before backward compatibility is implemented
        """
        setup_plan_script = repo_root / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'

        if not setup_plan_script.exists():
            pytest.skip("setup-plan.sh not found")

        # Run plan generation on legacy spec
        result = subprocess.run([
            str(setup_plan_script),
            '--json'
        ], cwd=legacy_feature_spec, capture_output=True, text=True)

        # Should succeed even without test artifacts (backward compatibility)
        # This will fail until backward compatibility is implemented
        if result.returncode != 0:
            if 'test' in result.stderr.lower():
                pytest.fail("Enhanced /plan requires tests for legacy specs - backward compatibility broken")
            else:
                pytest.fail(f"Plan generation failed for legacy spec: {result.stderr}")

        # Should generate basic plan
        plan_file = legacy_feature_spec / "plan.md"
        assert plan_file.exists(), "Plan not generated for legacy specification"

        # Plan should be functional even without test integration
        with open(plan_file) as f:
            plan_content = f.read()

        assert len(plan_content) > 100, "Generated plan too minimal for legacy spec"

    def test_legacy_specs_work_with_enhanced_task(self, repo_root, legacy_feature_spec):
        """
        GIVEN: A legacy specification with plan but no test artifacts
        WHEN: I run the enhanced /task command
        THEN: Should generate basic tasks without test mappings

        NOTE: This test MUST FAIL before backward compatibility is implemented
        """
        # First generate a plan for the legacy spec
        setup_plan_script = repo_root / '.specify' / 'scripts' / 'bash' / 'setup-plan.sh'

        if not setup_plan_script.exists():
            pytest.skip("setup-plan.sh not found")

        result = subprocess.run([
            str(setup_plan_script)
        ], cwd=legacy_feature_spec, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Plan generation failed for legacy spec")

        # Now try task generation
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=legacy_feature_spec, capture_output=True, text=True)

        # Should succeed without test artifacts
        # This will fail until backward compatibility is implemented
        if result.returncode != 0:
            if 'test' in result.stderr.lower():
                pytest.fail("Enhanced /task requires tests for legacy specs - backward compatibility broken")
            else:
                pytest.fail(f"Task generation failed for legacy spec: {result.stderr}")

        # Should generate basic tasks
        tasks_file = legacy_feature_spec / "tasks.md"

        # This will fail until legacy task generation is implemented
        if not tasks_file.exists():
            pytest.fail("Enhanced /task doesn't generate tasks for legacy specs - implement backward compatibility")

        with open(tasks_file) as f:
            tasks_content = f.read()

        # Should have basic task structure even without test mappings
        assert 'T0' in tasks_content, "Legacy tasks not properly numbered"
        assert len(tasks_content) > 200, "Legacy tasks too minimal"

    def test_workflow_validator_handles_legacy_specs(self, repo_root, legacy_feature_spec):
        """
        GIVEN: A legacy specification without test artifacts
        WHEN: I run workflow validation
        THEN: Should report appropriate state without requiring tests phase

        NOTE: This test MUST FAIL before legacy workflow validation is implemented
        """
        validate_workflow_script = repo_root / '.specify' / 'scripts' / 'bash' / 'validate-workflow.sh'

        if not validate_workflow_script.exists():
            pytest.skip("validate-workflow.sh not found")

        result = subprocess.run([
            str(validate_workflow_script),
            '--json',
            str(legacy_feature_spec)
        ], capture_output=True, text=True)

        if result.returncode != 0:
            pytest.fail(f"Workflow validation failed for legacy spec: {result.stderr}")

        # Parse workflow state
        workflow_state = json.loads(result.stdout)

        # Should recognize legacy workflow without requiring tests phase
        # This will fail until legacy workflow recognition is implemented
        if 'tests' in workflow_state.get('next_phase', ''):
            pytest.fail("Workflow validator requires tests phase for legacy specs - implement legacy recognition")

        assert workflow_state['workflow_valid'], "Legacy workflow should be valid"

    def test_legacy_spec_can_be_upgraded_to_test_driven(self, repo_root, legacy_feature_spec):
        """
        GIVEN: A legacy specification
        WHEN: I add functional requirements and run /tests
        THEN: Should upgrade to test-driven workflow seamlessly

        NOTE: This test MUST FAIL before upgrade path is implemented
        """
        # Upgrade legacy spec by adding functional requirements
        spec_file = legacy_feature_spec / "spec.md"

        with open(spec_file) as f:
            original_content = f.read()

        upgraded_content = original_content + """

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST provide a help command that displays usage information
- **FR-002**: System MUST accept --help and -h flags
- **FR-003**: System MUST exit with code 0 after showing help

### User Scenarios & Testing *(mandatory)*

#### Primary User Story
As a user, I want to see help information when I request it.

#### Acceptance Scenarios
1. **Given** the application is installed, **When** I run --help, **Then** usage information is displayed
"""

        spec_file.write_text(upgraded_content)

        # Now try test generation on upgraded spec
        generate_tests_script = repo_root / '.specify' / 'scripts' / 'bash' / 'generate-tests.sh'

        if not generate_tests_script.exists():
            pytest.skip("generate-tests.sh not found")

        result = subprocess.run([
            str(generate_tests_script),
            '--json',
            str(spec_file),
            str(legacy_feature_spec)
        ], capture_output=True, text=True)

        # Should successfully generate tests for upgraded spec
        # This will fail until upgrade path is implemented
        if result.returncode != 0:
            pytest.fail(f"Cannot upgrade legacy spec to test-driven: {result.stderr}")

        # Verify test artifacts were created
        tests_dir = legacy_feature_spec / 'tests'
        assert tests_dir.exists(), "Tests not generated for upgraded legacy spec"

        # Should now follow full test-driven workflow
        assert True, "Legacy spec successfully upgraded to test-driven workflow"

    def test_mixed_legacy_and_test_driven_features_coexist(self, repo_root, tmp_path):
        """
        GIVEN: A repository with both legacy and test-driven features
        WHEN: I work on either type of feature
        THEN: Both should function correctly without interference

        NOTE: This test MUST FAIL before mixed workflow support is implemented
        """
        # Create legacy feature
        legacy_dir = tmp_path / "001-legacy"
        legacy_dir.mkdir()
        (legacy_dir / "spec.md").write_text("# Legacy Feature\nSimple legacy feature.")

        # Create test-driven feature
        test_driven_dir = tmp_path / "002-test-driven"
        test_driven_dir.mkdir()
        (test_driven_dir / "spec.md").write_text("""# Test-Driven Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST validate input

### User Scenarios & Testing *(mandatory)*

#### Primary User Story
As a user, I want input validation.
""")

        # Both should be recognizable by workflow validator
        validate_workflow_script = repo_root / '.specify' / 'scripts' / 'bash' / 'validate-workflow.sh'

        if not validate_workflow_script.exists():
            pytest.skip("validate-workflow.sh not found")

        # Test legacy feature validation
        result1 = subprocess.run([
            str(validate_workflow_script),
            '--json',
            str(legacy_dir)
        ], capture_output=True, text=True)

        # Test test-driven feature validation
        result2 = subprocess.run([
            str(validate_workflow_script),
            '--json',
            str(test_driven_dir)
        ], capture_output=True, text=True)

        # Both should validate successfully but with different workflows
        # This will fail until mixed workflow support is implemented
        assert result1.returncode == 0, "Legacy feature validation failed"
        assert result2.returncode == 0, "Test-driven feature validation failed"

        workflow1 = json.loads(result1.stdout)
        workflow2 = json.loads(result2.stdout)

        # Should detect different workflow types
        assert workflow1['workflow_valid'], "Legacy workflow should be valid"
        assert workflow2['workflow_valid'], "Test-driven workflow should be valid"

        # Next phases should be different
        # This will fail until workflow type detection is implemented
        assert workflow1['next_phase'] != workflow2['next_phase'], \
            "Mixed workflow detection not implemented - both features show same next phase"

if __name__ == "__main__":
    pytest.main([__file__])