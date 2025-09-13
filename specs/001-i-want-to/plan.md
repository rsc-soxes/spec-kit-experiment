# Implementation Plan: Test-Driven Spec-Kit Workflow Enhancement

**Branch**: `001-i-want-to` | **Date**: 2025-09-13 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-i-want-to/spec.md`

## Execution Flow (/plan command scope)
```
1. Load feature spec from Input path
   → If not found: ERROR "No feature spec at {path}"
2. Fill Technical Context (scan for NEEDS CLARIFICATION)
   → Detect Project Type from context (web=frontend+backend, mobile=app+api)
   → Set Structure Decision based on project type
3. Evaluate Constitution Check section below
   → If violations exist: Document in Complexity Tracking
   → If no justification possible: ERROR "Simplify approach first"
   → Update Progress Tracking: Initial Constitution Check
4. Execute Phase 0 → research.md
   → If NEEDS CLARIFICATION remain: ERROR "Resolve unknowns"
5. Execute Phase 1 → contracts, data-model.md, quickstart.md, agent-specific template file (e.g., `CLAUDE.md` for Claude Code, `.github/copilot-instructions.md` for GitHub Copilot, or `GEMINI.md` for Gemini CLI).
6. Re-evaluate Constitution Check section
   → If new violations: Refactor design, return to Phase 1
   → Update Progress Tracking: Post-Design Constitution Check
7. Plan Phase 2 → Describe task generation approach (DO NOT create tasks.md)
8. STOP - Ready for /tasks command
```

**IMPORTANT**: The /plan command STOPS at step 7. Phases 2-4 are executed by other commands:
- Phase 2: /tasks command creates tasks.md
- Phase 3-4: Implementation execution (manual or via tools)

## Summary
Enhance the Specify framework workflow to be test-driven by adding a `/tests` command between specification and planning phases, generating comprehensive test artifacts (unit tests, integration tests, contracts) that are then incorporated into implementation plans and tasks. This ensures test-first development with complete coverage guidance throughout the development process.

## Technical Context
**Language/Version**: Bash/Shell scripting for workflow automation
**Primary Dependencies**: Git, Markdown, JSON parsing utilities
**Storage**: File-based (markdown templates, JSON output)
**Testing**: Bash script testing, Markdown template validation
**Target Platform**: Unix-like systems (macOS, Linux)
**Project Type**: single - CLI tool enhancement
**Performance Goals**: Sub-second command execution for workflow operations
**Constraints**: Must maintain backward compatibility with existing specifications
**Scale/Scope**: 3 new commands (/tests), 2 modified commands (/plan, /task), 1 new template

## Constitution Check
*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Simplicity**:
- Projects: 1 (CLI workflow enhancement)
- Using framework directly? (direct bash scripting, no wrapper frameworks)
- Single data model? (markdown-based templates with JSON metadata)
- Avoiding patterns? (no complex abstractions, direct file manipulation)

**Architecture**:
- EVERY feature as library? (workflow commands as self-contained scripts)
- Libraries listed: test-generator (test artifact generation), workflow-validator (sequence enforcement), template-engine (markdown processing)
- CLI per library: /tests --help/--json, enhanced /plan, enhanced /task
- Library docs: llms.txt format planned? (markdown-based documentation)

**Testing (NON-NEGOTIABLE)**:
- RED-GREEN-Refactor cycle enforced? (tests must be written before implementation)
- Git commits show tests before implementation? (workflow enforces test-first)
- Order: Contract→Integration→E2E→Unit strictly followed? (built into /tests command)
- Real dependencies used? (actual bash execution, real file operations)
- Integration tests for: new workflow commands, template changes, JSON parsing
- FORBIDDEN: Implementation before test, skipping RED phase

**Observability**:
- Structured logging included? (JSON output for automation, human-readable for manual use)
- Frontend logs → backend? (N/A - CLI tool)
- Error context sufficient? (detailed error messages with file paths and line numbers)

**Versioning**:
- Version number assigned? (Framework version increment required)
- BUILD increments on every change? (Git-based versioning)
- Breaking changes handled? (backward compatibility maintained, migration path documented)

## Project Structure

### Documentation (this feature)
```
specs/001-i-want-to/
├── plan.md              # This file (/plan command output)
├── research.md          # Phase 0 output (/plan command)
├── data-model.md        # Phase 1 output (/plan command)
├── quickstart.md        # Phase 1 output (/plan command)
├── contracts/           # Phase 1 output (/plan command)
└── tasks.md             # Phase 2 output (/tasks command - NOT created by /plan)
```

### Source Code (repository root)
```
# Option 1: Single project (DEFAULT)
.specify/
├── scripts/bash/
│   ├── generate-tests.sh        # NEW: Test artifact generation
│   ├── validate-workflow.sh     # NEW: Workflow sequence validation
│   ├── create-new-feature.sh    # EXISTING
│   ├── setup-plan.sh           # MODIFIED: Check for test artifacts
│   └── check-task-prerequisites.sh # MODIFIED: Validate test requirements
├── templates/
│   ├── tests-template.md        # NEW: Test generation template
│   ├── spec-template.md         # EXISTING
│   ├── plan-template.md         # MODIFIED: Reference test artifacts
│   └── tasks-template.md        # MODIFIED: Include test mappings
└── memory/
    └── constitution.md          # EXISTING

.claude/commands/
├── tests.md                     # NEW: Test generation command
├── specify.md                   # EXISTING
├── plan.md                      # MODIFIED: Incorporate tests
└── tasks.md                     # MODIFIED: Attach test requirements
```

**Structure Decision**: DEFAULT to Option 1 - Single CLI tool enhancement project

## Phase 0: Outline & Research
1. **Extract unknowns from Technical Context** above:
   - Research bash JSON parsing best practices for cross-platform compatibility
   - Research markdown template processing without external dependencies
   - Research workflow validation patterns for CLI tools
   - Research test artifact generation strategies for specification-driven development

2. **Generate and dispatch research agents**:
   ```
   Task: "Research bash JSON parsing libraries and built-in capabilities for cross-platform CLI tools"
   Task: "Find best practices for markdown template processing in bash without external dependencies"
   Task: "Research workflow validation patterns for ensuring command sequence in CLI tools"
   Task: "Find specification-driven test generation approaches and templates"
   ```

3. **Consolidate findings** in `research.md` using format:
   - Decision: [what was chosen]
   - Rationale: [why chosen]
   - Alternatives considered: [what else evaluated]

**Output**: research.md with all technical decisions resolved

## Phase 1: Design & Contracts
*Prerequisites: research.md complete*

1. **Extract entities from feature spec** → `data-model.md`:
   - Test Artifact: Generated test specifications including unit tests, integration tests, and contracts
   - Test Case: Individual test scenario with given/when/then structure derived from functional requirements
   - Contract Specification: API boundary definitions including input/output validation and error conditions
   - Task-Test Mapping: Association between implementation tasks and their required test validations
   - Workflow State: Current position in the specify → tests → plan → task sequence with validation gates

2. **Generate API contracts** from functional requirements:
   - /tests command: Input (spec.md) → Output (test artifacts in JSON + markdown)
   - Enhanced /plan command: Input (spec.md + test artifacts) → Output (plan.md with test references)
   - Enhanced /task command: Input (plan.md + test artifacts) → Output (tasks.md with test mappings)
   - Workflow validation: Input (current state) → Output (validation result + next allowed commands)

3. **Generate contract tests** from contracts:
   - Test /tests command with valid specification → generates expected test artifacts
   - Test /plan command with missing test artifacts → returns validation error
   - Test /task command with missing plan → returns validation error
   - Test workflow validation with invalid sequence → returns error with guidance

4. **Extract test scenarios** from user stories:
   - Scenario 1: Complete workflow (specify → tests → plan → task) execution
   - Scenario 2: Backward compatibility with existing specifications
   - Scenario 3: Error handling for incomplete workflow state
   - Scenario 4: Parallel execution support in generated tasks

5. **Update agent file incrementally** (O(1) operation):
   - Run `/scripts/bash/update-agent-context.sh claude` for Claude Code
   - Add new workflow commands and their purposes
   - Add test-driven development emphasis
   - Add template structure updates
   - Preserve existing constitutional requirements

**Output**: data-model.md, /contracts/*, failing tests, quickstart.md, CLAUDE.md update

## Phase 2: Task Planning Approach
*This section describes what the /tasks command will do - DO NOT execute during /plan*

**Task Generation Strategy**:
- Load `/templates/tasks-template.md` as base
- Generate tasks from Phase 1 design docs (contracts, data model, quickstart)
- Each workflow command → implementation task with test requirements
- Each template → creation/modification task with validation
- Each integration point → testing task with error scenarios
- Each backward compatibility requirement → validation task

**Ordering Strategy**:
- TDD order: Test creation before command implementation
- Dependency order: Core scripts before command wrappers before templates
- Mark [P] for parallel execution (independent command implementations)
- Workflow validation tasks run sequentially to ensure integration

**Estimated Output**: 15-20 numbered, ordered tasks in tasks.md focusing on:
- T001-T005: Test artifact generation implementation
- T006-T010: Workflow validation and command enhancement
- T011-T015: Template updates and integration testing
- T016-T020: Documentation and backward compatibility validation

**IMPORTANT**: This phase is executed by the /tasks command, NOT by /plan

## Phase 3+: Future Implementation
*These phases are beyond the scope of the /plan command*

**Phase 3**: Task execution (/tasks command creates tasks.md)
**Phase 4**: Implementation (execute tasks.md following constitutional principles)
**Phase 5**: Validation (run tests, execute quickstart.md, performance validation)

## Complexity Tracking
*Fill ONLY if Constitution Check has violations that must be justified*

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |

## Progress Tracking
*This checklist is updated during execution flow*

**Phase Status**:
- [x] Phase 0: Research complete (/plan command)
- [x] Phase 1: Design complete (/plan command)
- [x] Phase 2: Task planning complete (/plan command - describe approach only)
- [ ] Phase 3: Tasks generated (/tasks command)
- [ ] Phase 4: Implementation complete
- [ ] Phase 5: Validation passed

**Gate Status**:
- [x] Initial Constitution Check: PASS
- [x] Post-Design Constitution Check: PASS
- [x] All NEEDS CLARIFICATION resolved
- [x] Complexity deviations documented

---
*Based on Constitution v2.1.1 - See `/memory/constitution.md`*