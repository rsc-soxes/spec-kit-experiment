# Tasks: Test-Driven Spec-Kit Workflow Enhancement

**Input**: Design documents from `/specs/001-i-want-to/`
**Prerequisites**: plan.md (required), research.md, data-model.md, contracts/

## Execution Flow (main)
```
1. Load plan.md from feature directory
   → If not found: ERROR "No implementation plan found"
   → Extract: tech stack, libraries, structure
2. Load optional design documents:
   → data-model.md: Extract entities → model tasks
   → contracts/: Each file → contract test task
   → research.md: Extract decisions → setup tasks
3. Generate tasks by category:
   → Setup: project init, dependencies, linting
   → Tests: contract tests, integration tests
   → Core: models, services, CLI commands
   → Integration: DB, middleware, logging
   → Polish: unit tests, performance, docs
4. Apply task rules:
   → Different files = mark [P] for parallel
   → Same file = sequential (no [P])
   → Tests before implementation (TDD)
5. Number tasks sequentially (T001, T002...)
6. Generate dependency graph
7. Create parallel execution examples
8. Validate task completeness:
   → All contracts have tests?
   → All entities have models?
   → All endpoints implemented?
9. Return: SUCCESS (tasks ready for execution)
```

## Format: `[ID] [P?] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- Include exact file paths in descriptions

## Path Conventions
- **Single project**: `.specify/`, `tests/`, `.claude/commands/` at repository root
- Paths shown below assume Specify framework structure per implementation plan

## Phase 3.1: Setup & Infrastructure
- [ ] T001 Create test generation infrastructure: `.specify/scripts/bash/generate-tests.sh`
- [ ] T002 [P] Create workflow validation utility: `.specify/scripts/bash/validate-workflow.sh`
- [ ] T003 [P] Create JSON parsing utility functions in `.specify/scripts/bash/common.sh`
- [ ] T004 [P] Create markdown template processing utility in `.specify/scripts/bash/template-processor.sh`

## Phase 3.2: Tests First (TDD) ⚠️ MUST COMPLETE BEFORE 3.3
**CRITICAL: These tests MUST be written and MUST FAIL before ANY implementation**

### Contract Tests for New Commands
- [ ] T005 [P] Contract test `/tests` command in `tests/contract/test_tests_command.py` (validates JSON schema from contracts/tests-command.json)
- [ ] T006 [P] Contract test enhanced `/plan` command in `tests/contract/test_enhanced_plan_command.py` (validates integration with test artifacts)
- [ ] T007 [P] Contract test enhanced `/task` command in `tests/contract/test_enhanced_task_command.py` (validates test-to-task mappings)

### Integration Tests for Workflow Scenarios
- [ ] T008 [P] Integration test complete workflow in `tests/integration/test_complete_workflow.py` (specify → tests → plan → task sequence)
- [ ] T009 [P] Integration test backward compatibility in `tests/integration/test_backward_compatibility.py` (existing specs work with enhanced commands)
- [ ] T010 [P] Integration test error handling in `tests/integration/test_error_handling.py` (workflow sequence enforcement)
- [ ] T011 [P] Integration test parallel task generation in `tests/integration/test_parallel_tasks.py` (validates [P] task identification)

### Unit Tests for Core Components
- [ ] T012 [P] Unit test JSON parsing functions in `tests/unit/test_json_parser.py` (validates jq wrapper functions)
- [ ] T013 [P] Unit test template processing in `tests/unit/test_template_processor.py` (validates markdown processing)
- [ ] T014 [P] Unit test workflow state validation in `tests/unit/test_workflow_validator.py` (validates sequence enforcement)
- [ ] T015 [P] Unit test test artifact generation in `tests/unit/test_test_generator.py` (validates test case creation)

## Phase 3.3: Core Implementation (ONLY after tests are failing)

### Core Utilities Implementation
- [ ] T016 [P] Implement JSON parsing utility with jq in `.specify/scripts/bash/common.sh` (make T012 pass)
- [ ] T017 [P] Implement markdown template processor in `.specify/scripts/bash/template-processor.sh` (make T013 pass)
- [ ] T018 [P] Implement workflow state validator in `.specify/scripts/bash/validate-workflow.sh` (make T014 pass)

### Test Generation System
- [ ] T019 Implement test artifact generator in `.specify/scripts/bash/generate-tests.sh` (make T015 pass, depends on T016-T018)
- [ ] T020 [P] Create test generation templates in `.specify/templates/tests/` directory
- [ ] T021 [P] Create contract test template in `.specify/templates/tests/contract-test.j2`
- [ ] T022 [P] Create integration test template in `.specify/templates/tests/integration-test.j2`
- [ ] T023 [P] Create unit test template in `.specify/templates/tests/unit-test.j2`

### Command Implementations
- [ ] T024 Implement `/tests` command in `.claude/commands/tests.md` (make T005 pass, depends on T019)
- [ ] T025 Enhance `/plan` command in `.claude/commands/plan.md` (make T006 pass, integrate test artifacts)
- [ ] T026 Enhance `/task` command in `.claude/commands/tasks.md` (make T007 pass, attach test requirements)

### Script Modifications
- [ ] T027 Enhance `setup-plan.sh` to check for test artifacts (support enhanced workflow validation)
- [ ] T028 Enhance `check-task-prerequisites.sh` to validate test requirements (ensure tests exist before task generation)

## Phase 3.4: Integration & Workflow Validation
- [ ] T029 Integrate test generation with existing `create-new-feature.sh` workflow
- [ ] T030 Add workflow sequence validation to all commands (prevent skipping phases)
- [ ] T031 Add comprehensive error handling and recovery mechanisms
- [ ] T032 Implement state persistence for workflow tracking across command executions

## Phase 3.5: Polish & Documentation
- [ ] T033 [P] Create comprehensive validation tests for all workflow scenarios in `tests/validation/`
- [ ] T034 [P] Performance optimization for test generation (target <2 seconds for complete test suite)
- [ ] T035 [P] Update CLAUDE.md with test-driven workflow guidance (document new commands and patterns)
- [ ] T036 [P] Create user documentation for test-driven workflow in `docs/test-driven-workflow.md`
- [ ] T037 Execute quickstart validation scenarios from `quickstart.md` (ensure all 4 scenarios pass)
- [ ] T038 Cleanup and refactoring: remove code duplication, optimize for maintainability

## Dependencies
- **Setup before everything**: T001-T004 must complete before any other phase
- **Tests before implementation**: T005-T015 must complete and FAIL before T016-T028
- **Core utilities before test generation**: T016-T018 must complete before T019
- **Test generation before commands**: T019-T023 must complete before T024-T026
- **Core implementation before integration**: T016-T028 must complete before T029-T032
- **Implementation before polish**: All previous phases before T033-T038

## Parallel Execution Examples

### Phase 3.1: Setup (All Parallel)
```bash
# Launch T002-T004 together (T001 first as foundation):
Task: "Create workflow validation utility: .specify/scripts/bash/validate-workflow.sh"
Task: "Create JSON parsing utility functions in .specify/scripts/bash/common.sh"
Task: "Create markdown template processing utility in .specify/scripts/bash/template-processor.sh"
```

### Phase 3.2: Test Creation (All Parallel)
```bash
# Launch T005-T015 together (all independent test files):
Task: "Contract test /tests command in tests/contract/test_tests_command.py"
Task: "Integration test complete workflow in tests/integration/test_complete_workflow.py"
Task: "Unit test JSON parsing functions in tests/unit/test_json_parser.py"
# ... (continue with remaining test tasks)
```

### Phase 3.3: Implementation Components (Utilities Parallel)
```bash
# Launch T016-T018 together, then T020-T023:
Task: "Implement JSON parsing utility with jq in .specify/scripts/bash/common.sh"
Task: "Implement markdown template processor in .specify/scripts/bash/template-processor.sh"
Task: "Implement workflow state validator in .specify/scripts/bash/validate-workflow.sh"
```

## Task Generation Rules Applied

### From Contracts (3 files → 3 contract test tasks)
- `contracts/tests-command.json` → T005 contract test
- `contracts/enhanced-plan-command.json` → T006 contract test
- `contracts/enhanced-task-command.json` → T007 contract test

### From Data Model (5 entities → Core implementation tasks)
- Test Artifact → T015 (unit test), T019 (implementation)
- Test Case → T008, T015 (integration/unit tests)
- Contract Specification → T005-T007 (contract tests)
- Task-Test Mapping → T026 (enhanced /task command)
- Workflow State → T014, T018 (validation tests/implementation)

### From User Stories (4 quickstart scenarios → 4 integration tests)
- Complete workflow scenario → T008 integration test
- Backward compatibility scenario → T009 integration test
- Error handling scenario → T010 integration test
- Parallel execution scenario → T011 integration test

### Ordering Applied
- Setup (T001-T004) → Tests (T005-T015) → Core (T016-T028) → Integration (T029-T032) → Polish (T033-T038)
- Dependencies prevent inappropriate parallel execution
- TDD enforced: All tests must fail before implementation begins

## Validation Checklist
*GATE: Checked before task execution*

- [x] All contracts have corresponding tests (T005-T007)
- [x] All entities have model/implementation tasks (T014-T019)
- [x] All tests come before implementation (Phase 3.2 before 3.3)
- [x] Parallel tasks truly independent (different files, no shared dependencies)
- [x] Each task specifies exact file path
- [x] No task modifies same file as another [P] task
- [x] Test-driven workflow: Tests fail → Implementation → Tests pass

## Notes
- **[P] tasks** = different files, no dependencies, can run simultaneously
- **Verify tests fail** before implementing (critical TDD requirement)
- **Commit after each task** for granular progress tracking
- **Absolute file paths** used throughout for clarity
- **Backward compatibility** maintained for existing specifications