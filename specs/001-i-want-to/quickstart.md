# Quickstart Guide: Test-Driven Spec-Kit Workflow Enhancement

**Feature**: Test-Driven Spec-Kit Workflow Enhancement
**Purpose**: Validate the enhanced workflow through executable test scenarios
**Last Updated**: 2025-09-13

## Overview

This quickstart guide provides step-by-step validation scenarios for the new test-driven workflow: specify → tests → plan → task. Each scenario can be executed to verify that the enhancement works correctly.

## Prerequisites

Before running these scenarios, ensure:
- Git repository with Specify framework is initialized
- Claude Code CLI is available with enhanced commands
- Required dependencies (jq, bash 4+) are installed
- Write permissions to the repository directory

## Scenario 1: Complete Workflow Execution

**Purpose**: Validate the full specify → tests → plan → task sequence

### Step 1: Create Feature Specification
```bash
# Start from main branch
git checkout main

# Create a new feature specification
/specify "Add user authentication with login, logout, and password reset functionality"
```

**Expected Output**:
- New feature branch created (e.g., `002-add-user-authentication`)
- Specification file created at `specs/002-add-user-authentication/spec.md`
- Specification contains functional requirements for authentication

**Validation**:
```bash
# Verify branch creation
git branch --show-current | grep -E '^[0-9]{3}-'

# Verify specification file exists and is valid
test -f specs/*/spec.md && echo "✓ Specification created"

# Verify functional requirements are present
grep -E "FR-[0-9]{3}" specs/*/spec.md && echo "✓ Requirements found"
```

### Step 2: Generate Test Artifacts
```bash
# Generate comprehensive test artifacts from specification
/tests
```

**Expected Output**:
- Test artifacts directory created: `tests/`
- Contract tests generated for authentication endpoints
- Integration tests generated for user workflows
- Unit tests generated for authentication logic
- Test summary report showing coverage

**Validation**:
```bash
# Verify test directory structure
ls tests/ | grep -E "(contract|integration|unit)" && echo "✓ Test structure created"

# Verify test files were generated
find tests/ -name "*.py" -o -name "*.md" | wc -l | awk '$1 > 0 {print "✓ Test files generated"}'

# Verify tests are failing initially (TDD requirement)
pytest tests/ --tb=no 2>/dev/null | grep -E "[0-9]+ failed" && echo "✓ Tests failing as expected"
```

### Step 3: Create Implementation Plan
```bash
# Generate implementation plan incorporating test artifacts
/plan "Focus on security best practices and backward compatibility"
```

**Expected Output**:
- Implementation plan created at `specs/*/plan.md`
- Plan references generated test artifacts
- Technical decisions documented in `research.md`
- Data model defined in `data-model.md`
- Contract specifications in `contracts/` directory

**Validation**:
```bash
# Verify plan file exists and references tests
test -f specs/*/plan.md && echo "✓ Implementation plan created"

# Verify test integration in plan
grep -i "test" specs/*/plan.md && echo "✓ Tests referenced in plan"

# Verify supporting artifacts
ls specs/*/ | grep -E "(research|data-model|contracts)" && echo "✓ Design artifacts created"
```

### Step 4: Generate Implementation Tasks
```bash
# Generate implementation tasks with test attachments
/task "Prioritize parallel execution and maintain test-first approach"
```

**Expected Output**:
- Task list created at `specs/*/tasks.md`
- Each task includes test requirements and validation criteria
- Tasks ordered by dependencies with parallel execution markers
- Test-to-task mappings clearly defined

**Validation**:
```bash
# Verify tasks file exists
test -f specs/*/tasks.md && echo "✓ Tasks file created"

# Verify test requirements in tasks
grep -E "test.*\.py" specs/*/tasks.md && echo "✓ Test files referenced in tasks"

# Verify parallel execution markers
grep "\[P\]" specs/*/tasks.md && echo "✓ Parallel tasks identified"

# Verify task dependencies
grep -E "T[0-9]{3}" specs/*/tasks.md && echo "✓ Task IDs assigned"
```

## Scenario 2: Backward Compatibility Validation

**Purpose**: Ensure existing specifications work with enhanced workflow

### Step 1: Test with Minimal Specification
```bash
# Create a simple specification without detailed requirements
/specify "Create a help command that shows usage information"
```

### Step 2: Attempt Test Generation
```bash
# Try to generate tests from minimal specification
/tests
```

**Expected Behavior**:
- System should handle gracefully with appropriate warnings
- Generate basic test structure even with limited detail
- Provide guidance for improving specification quality

### Step 3: Verify Fallback Behavior
```bash
# Verify traditional workflow still works
/plan "Simple implementation with basic testing"
/task
```

**Validation**:
```bash
# Verify all files created despite minimal specification
ls specs/*/ | grep -E "(spec|plan|tasks)" | wc -l | awk '$1 >= 3 {print "✓ Backward compatibility maintained"}'
```

## Scenario 3: Error Handling and Recovery

**Purpose**: Validate workflow enforcement and error recovery

### Step 1: Test Workflow Sequence Enforcement
```bash
# Start fresh feature
/specify "Add file upload with virus scanning and storage"

# Try to skip tests phase - should fail
/plan "Direct to planning without tests"
```

**Expected Behavior**:
- Error message indicating tests must be generated first
- Clear guidance on required next step
- Workflow state preserved for recovery

### Step 2: Test Recovery from Error State
```bash
# Generate required tests
/tests

# Now planning should succeed
/plan "Implement after tests are ready"
```

**Validation**:
```bash
# Verify error was handled gracefully and recovery worked
test -f specs/*/plan.md && echo "✓ Recovery successful"
```

## Scenario 4: Parallel Task Execution

**Purpose**: Validate parallel execution capabilities in generated tasks

### Step 1: Generate Feature with Multiple Components
```bash
/specify "Build analytics dashboard with user metrics, performance charts, and export functionality"
/tests
/plan "Modular architecture with independent components"
/task "Optimize for parallel development by multiple team members"
```

### Step 2: Verify Parallel Task Structure
```bash
# Check for parallel execution markers
grep -E "T[0-9]{3}.*\[P\]" specs/*/tasks.md && echo "✓ Parallel tasks identified"

# Verify independent file paths for parallel tasks
grep -A 2 "\[P\]" specs/*/tasks.md | grep -E "src/.*\.py" && echo "✓ Independent implementation files"
```

## Performance Validation

### Command Execution Time
```bash
# Measure workflow performance
time {
    /specify "Test performance of workflow commands"
    /tests
    /plan
    /task
}
```

**Expected Performance**:
- Total workflow time: < 10 seconds
- Individual command time: < 3 seconds each
- Memory usage: < 100MB peak

### File System Validation
```bash
# Verify file system state is clean and organized
find specs/ -name "*.md" | xargs ls -la
find tests/ -name "*.py" | head -5
```

## Cleanup

After running quickstart scenarios:

```bash
# Return to main branch
git checkout main

# Clean up test branches (optional)
git branch | grep -E '^[0-9]{3}-' | xargs -r git branch -D

# Verify repository is clean
git status
```

## Success Criteria

The quickstart validation is successful when:

✅ **Complete Workflow**: All four commands execute in sequence without errors
✅ **Test Integration**: Generated tests are referenced in plans and attached to tasks
✅ **Backward Compatibility**: Existing minimal specifications still work
✅ **Error Handling**: Invalid workflow sequences are caught and provide clear guidance
✅ **Parallel Execution**: Tasks are properly marked and organized for parallel development
✅ **Performance**: All commands execute within acceptable time limits
✅ **File Organization**: All artifacts are created in expected locations with proper structure

## Troubleshooting

### Common Issues

**Issue**: Tests command fails with "specification too vague"
**Solution**: Add more specific functional requirements and user scenarios to specification

**Issue**: Plan command fails with "test artifacts missing"
**Solution**: Ensure `/tests` command completed successfully before running `/plan`

**Issue**: Generated tests all pass immediately
**Solution**: Verify no implementation exists; tests should fail initially in TDD approach

**Issue**: Task command generates no parallel tasks
**Solution**: Ensure plan identifies independent components that can be developed separately

This quickstart guide serves as both validation documentation and user acceptance testing for the enhanced workflow.