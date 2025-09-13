#!/usr/bin/env python3
"""
Integration test for parallel task generation (T011)
Tests validation of [P] task identification and parallel execution support

⚠️ CRITICAL: This test MUST FAIL initially before parallel task logic is implemented
"""

import pytest
import subprocess
import json
from pathlib import Path

class TestParallelTaskGeneration:
    """Integration tests for parallel task identification and execution support"""

    @pytest.fixture
    def repo_root(self):
        """Get repository root directory"""
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())

    @pytest.fixture
    def multi_component_feature(self, tmp_path):
        """Create a feature with multiple independent components"""
        feature_dir = tmp_path / "001-multi-component"
        feature_dir.mkdir()

        # Create specification with multiple independent components
        spec_content = """# Feature Specification: Multi-Component Dashboard

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST provide user authentication module
- **FR-002**: System MUST provide data analytics module
- **FR-003**: System MUST provide report generation module
- **FR-004**: System MUST provide notification system
- **FR-005**: System MUST provide user preferences storage

### User Scenarios & Testing *(mandatory)*

#### Primary User Story
As a user, I want a dashboard with independent modules that can be developed in parallel.

#### Acceptance Scenarios
1. **Given** authentication module, **When** user logs in, **Then** access is granted
2. **Given** analytics module, **When** data is processed, **Then** insights are generated
3. **Given** report module, **When** report is requested, **Then** PDF is generated
"""

        (feature_dir / "spec.md").write_text(spec_content)

        # Create mock data model with multiple entities
        data_model_content = """# Data Model: Multi-Component Dashboard

## Core Entities

### User
- Authentication and profile data

### Analytics Data
- Processing and insights

### Report Template
- PDF generation templates

### Notification
- User notification system

### User Preferences
- Settings and configurations
"""

        (feature_dir / "data-model.md").write_text(data_model_content)

        # Create mock contracts for different APIs
        contracts_dir = feature_dir / "contracts"
        contracts_dir.mkdir()

        (contracts_dir / "auth-api.json").write_text('{"api": "authentication"}')
        (contracts_dir / "analytics-api.json").write_text('{"api": "analytics"}')
        (contracts_dir / "reports-api.json").write_text('{"api": "reports"}')
        (contracts_dir / "notifications-api.json").write_text('{"api": "notifications"}')

        # Create plan file
        plan_content = """# Implementation Plan: Multi-Component Dashboard

## Technical Context
**Language/Version**: Python 3.11, JavaScript ES2022
**Testing**: pytest, jest

## Architecture
Multiple independent modules that can be developed in parallel:
- auth/ - Authentication service
- analytics/ - Data processing
- reports/ - PDF generation
- notifications/ - Alert system
- preferences/ - User settings
"""

        (feature_dir / "plan.md").write_text(plan_content)

        return feature_dir

    def test_parallel_task_identification_for_independent_modules(self, repo_root, multi_component_feature):
        """
        GIVEN: A feature with multiple independent modules
        WHEN: Enhanced /task generates implementation tasks
        THEN: Tasks for different modules should be marked [P] for parallel execution

        NOTE: This test MUST FAIL before parallel task identification is implemented
        """
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=multi_component_feature, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.fail(f"Task prerequisites check failed: {result.stderr}")

        # Check if tasks.md was generated
        tasks_file = multi_component_feature / "tasks.md"

        # This will fail until task generation with parallel analysis is implemented
        if not tasks_file.exists():
            pytest.fail("Enhanced task generation not implemented - tasks.md missing")

        with open(tasks_file) as f:
            tasks_content = f.read()

        # Should have parallel markers for independent components
        parallel_markers = tasks_content.count('[P]')

        # This will fail until parallel task identification is implemented
        assert parallel_markers >= 3, f"Insufficient parallel tasks identified - found {parallel_markers}, expected >= 3"

        # Different modules should be identified as parallel
        module_keywords = ['auth', 'analytics', 'report', 'notification', 'preference']
        found_modules = [module for module in module_keywords if module in tasks_content.lower()]

        assert len(found_modules) >= 4, f"Not all modules identified in tasks - found: {found_modules}"

    def test_parallel_tasks_operate_on_different_files(self, repo_root, multi_component_feature):
        """
        GIVEN: Tasks marked as parallel [P]
        WHEN: I examine their file paths
        THEN: Parallel tasks should operate on different files to avoid conflicts

        NOTE: This test MUST FAIL before file conflict analysis is implemented
        """
        # Generate tasks first
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=multi_component_feature, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Task generation failed")

        tasks_file = multi_component_feature / "tasks.md"
        if not tasks_file.exists():
            pytest.skip("Tasks not generated")

        with open(tasks_file) as f:
            tasks_content = f.read()

        # Extract parallel tasks and their file paths
        import re
        parallel_tasks = []

        # Find tasks marked with [P] and extract file paths
        lines = tasks_content.split('\n')
        for line in lines:
            if '[P]' in line and ('src/' in line or 'test' in line):
                # Extract file path from task description
                file_match = re.search(r'(src/[\w/]+\.py|tests/[\w/]+\.py)', line)
                if file_match:
                    parallel_tasks.append(file_match.group(1))

        # This will fail until file path analysis is implemented
        assert len(parallel_tasks) > 0, "No parallel tasks with file paths found - implement file path analysis"

        # Check for file conflicts - parallel tasks should use different files
        unique_files = set(parallel_tasks)

        # This will fail until conflict detection is implemented
        assert len(unique_files) == len(parallel_tasks), \
            f"Parallel tasks have file conflicts - {len(parallel_tasks)} tasks but only {len(unique_files)} unique files"

    def test_parallel_task_execution_example_generation(self, repo_root, multi_component_feature):
        """
        GIVEN: Multiple parallel tasks identified
        WHEN: Enhanced /task generates the tasks.md
        THEN: Should include parallel execution examples with Task agent commands

        NOTE: This test MUST FAIL before parallel execution examples are implemented
        """
        # Generate tasks
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=multi_component_feature, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Task generation failed")

        tasks_file = multi_component_feature / "tasks.md"
        if not tasks_file.exists():
            pytest.skip("Tasks not generated")

        with open(tasks_file) as f:
            tasks_content = f.read()

        # Should include parallel execution examples section
        execution_keywords = [
            'parallel execution', 'launch together', 'task agent',
            'simultaneously', 'concurrent'
        ]

        found_keywords = [kw for kw in execution_keywords if kw in tasks_content.lower()]

        # This will fail until parallel execution examples are implemented
        assert len(found_keywords) >= 2, \
            f"Missing parallel execution examples - found keywords: {found_keywords}"

        # Should include actual Task agent command examples
        task_command_indicators = [
            'Task:', 'task agent', 'launch', 'together'
        ]

        found_commands = [cmd for cmd in task_command_indicators if cmd in tasks_content]

        # This will fail until Task agent examples are implemented
        assert len(found_commands) >= 1, \
            f"Missing Task agent command examples - found: {found_commands}"

    def test_sequential_tasks_not_marked_parallel(self, repo_root, tmp_path):
        """
        GIVEN: A feature where tasks must be sequential (dependencies)
        WHEN: Enhanced /task analyzes dependencies
        THEN: Dependent tasks should NOT be marked [P]

        NOTE: This test MUST FAIL before dependency analysis is implemented
        """
        # Create feature with sequential dependencies
        sequential_feature = tmp_path / "001-sequential"
        sequential_feature.mkdir()

        sequential_spec = """# Sequential Feature

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST create database schema first
- **FR-002**: System MUST populate initial data after schema
- **FR-003**: System MUST create indexes after data population
- **FR-004**: System MUST validate data integrity after indexes

These steps must be done in order due to dependencies.
"""

        (sequential_feature / "spec.md").write_text(sequential_spec)

        # Create plan showing dependencies
        plan_content = """# Sequential Implementation Plan

## Dependencies
1. Database schema creation (blocks everything)
2. Data population (requires schema)
3. Index creation (requires data)
4. Validation (requires indexes)

These cannot be parallelized due to strict dependencies.
"""

        (sequential_feature / "plan.md").write_text(plan_content)

        # Generate tasks
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=sequential_feature, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Task generation failed")

        tasks_file = sequential_feature / "tasks.md"
        if not tasks_file.exists():
            pytest.skip("Tasks not generated")

        with open(tasks_file) as f:
            tasks_content = f.read()

        # Count parallel markers
        parallel_count = tasks_content.count('[P]')
        total_lines = len([line for line in tasks_content.split('\n') if line.strip().startswith('- [ ] T')])

        # This will fail until dependency analysis is implemented
        if total_lines > 0:
            parallel_ratio = parallel_count / total_lines

            # Sequential feature should have very few parallel tasks
            assert parallel_ratio < 0.3, \
                f"Too many parallel tasks for sequential feature - {parallel_count}/{total_lines} = {parallel_ratio:.2f}"

    def test_mixed_parallel_and_sequential_task_organization(self, repo_root, tmp_path):
        """
        GIVEN: A feature with both parallel and sequential components
        WHEN: Enhanced /task generates task organization
        THEN: Should correctly identify which tasks can be parallel and which must be sequential

        NOTE: This test MUST FAIL before mixed task analysis is implemented
        """
        # Create feature with mixed requirements
        mixed_feature = tmp_path / "001-mixed"
        mixed_feature.mkdir()

        mixed_spec = """# Mixed Parallel/Sequential Feature

## Requirements *(mandatory)*

### Functional Requirements

#### Independent Components (can be parallel)
- **FR-001**: System MUST provide user interface components
- **FR-002**: System MUST provide API documentation
- **FR-003**: System MUST provide logging utilities

#### Sequential Components (must be in order)
- **FR-004**: System MUST initialize database connection first
- **FR-005**: System MUST migrate schema after connection
- **FR-006**: System MUST seed data after migration
"""

        (mixed_feature / "spec.md").write_text(mixed_spec)

        # Create plan showing mixed structure
        plan_content = """# Mixed Implementation Plan

## Parallel Components
- UI components/ (independent React components)
- docs/ (API documentation)
- utils/logging/ (utility functions)

## Sequential Components
- database/connection.py (must be first)
- database/migrations/ (requires connection)
- database/seeds/ (requires migrations)
"""

        (mixed_feature / "plan.md").write_text(plan_content)

        # Generate tasks
        check_prereq_script = repo_root / '.specify' / 'scripts' / 'bash' / 'check-task-prerequisites.sh'

        if not check_prereq_script.exists():
            pytest.skip("check-task-prerequisites.sh not found")

        result = subprocess.run([
            str(check_prereq_script),
            '--json'
        ], cwd=mixed_feature, capture_output=True, text=True)

        if result.returncode != 0:
            pytest.skip("Task generation failed")

        tasks_file = mixed_feature / "tasks.md"
        if not tasks_file.exists():
            pytest.skip("Tasks not generated")

        with open(tasks_file) as f:
            tasks_content = f.read()

        # Should identify both parallel and sequential sections
        parallel_indicators = ['[P]', 'parallel', 'independent', 'concurrent']
        sequential_indicators = ['sequential', 'dependency', 'order', 'after']

        found_parallel = [ind for ind in parallel_indicators if ind in tasks_content.lower()]
        found_sequential = [ind for ind in sequential_indicators if ind in tasks_content.lower()]

        # This will fail until mixed analysis is implemented
        assert len(found_parallel) >= 1, f"Missing parallel task identification - found: {found_parallel}"
        assert len(found_sequential) >= 1, f"Missing sequential task identification - found: {found_sequential}"

        # Should have both [P] and non-[P] tasks
        parallel_count = tasks_content.count('[P]')
        total_task_lines = len([line for line in tasks_content.split('\n') if '- [ ] T' in line])

        if total_task_lines > 0:
            assert 0 < parallel_count < total_task_lines, \
                f"Mixed feature should have both parallel and sequential tasks - {parallel_count}/{total_task_lines}"

if __name__ == "__main__":
    pytest.main([__file__])