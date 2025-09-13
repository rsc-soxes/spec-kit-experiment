# Data Model: Test-Driven Spec-Kit Workflow Enhancement

**Feature**: Test-Driven Spec-Kit Workflow Enhancement
**Last Updated**: 2025-09-13
**Source**: Functional requirements FR-001 through FR-012

## Core Entities

### Test Artifact
**Purpose**: Represents generated test specifications including unit tests, integration tests, and contracts

**Attributes**:
- `artifact_type`: Enum (contract, integration, unit) - Type of test artifact
- `source_requirement`: String - Reference to originating functional requirement (e.g., "FR-001")
- `test_file_path`: String - Absolute path to generated test file
- `scenario_count`: Integer - Number of test scenarios in the artifact
- `generation_timestamp`: DateTime - When the artifact was created
- `validation_status`: Enum (pending, failing, passing) - Current test execution status

**Validation Rules**:
- `artifact_type` must be one of: contract, integration, unit
- `source_requirement` must match pattern: FR-\d{3}
- `test_file_path` must be absolute and point to valid test directory
- `scenario_count` must be positive integer
- `validation_status` defaults to "pending" for new artifacts

**Relationships**:
- Belongs to one Workflow State
- References multiple Test Cases
- Maps to one or more Task-Test Mappings

### Test Case
**Purpose**: Individual test scenario with given/when/then structure derived from functional requirements

**Attributes**:
- `test_id`: String - Unique identifier (e.g., "TC-001")
- `description`: String - Human-readable test description
- `given_conditions`: Array[String] - Initial state preconditions
- `when_actions`: Array[String] - Actions to be performed
- `then_assertions`: Array[String] - Expected outcomes to validate
- `priority`: Enum (critical, high, medium, low) - Test execution priority
- `fr_traceability`: String - Link back to functional requirement

**Validation Rules**:
- `test_id` must follow pattern: TC-\d{3}
- `description` must be non-empty and under 200 characters
- At least one condition in each of given_conditions, when_actions, then_assertions
- `priority` defaults to "medium"
- `fr_traceability` must match existing functional requirement

**Relationships**:
- Belongs to one Test Artifact
- Can be referenced by multiple Task-Test Mappings

### Contract Specification
**Purpose**: API boundary definitions including input/output validation and error conditions

**Attributes**:
- `endpoint_path`: String - API endpoint path (e.g., "/api/tests")
- `http_method`: Enum (GET, POST, PUT, DELETE) - HTTP method
- `request_schema`: JSON Schema - Input validation schema
- `response_schema`: JSON Schema - Output validation schema
- `error_conditions`: Array[Object] - Error scenarios with status codes
- `authentication_required`: Boolean - Whether endpoint requires auth
- `rate_limiting`: Object - Rate limiting configuration if applicable

**Validation Rules**:
- `endpoint_path` must start with "/" and follow REST conventions
- `http_method` must be valid HTTP verb
- `request_schema` and `response_schema` must be valid JSON Schema objects
- `error_conditions` must include at least 400 (Bad Request) and 500 (Server Error)
- `authentication_required` defaults to false

**Relationships**:
- Belongs to one Test Artifact (contract type)
- Referenced by Contract Tests in test generation

### Task-Test Mapping
**Purpose**: Association between implementation tasks and their required test validations

**Attributes**:
- `task_id`: String - Reference to implementation task (e.g., "T001")
- `test_file_path`: String - Path to associated test file
- `validation_criteria`: Array[String] - Specific test assertions that must pass
- `prerequisite_tests`: Array[String] - Tests that must pass before this task
- `blocking_tests`: Array[String] - Tests that must fail before implementation
- `completion_gate`: Boolean - Whether all tests must pass for task completion

**Validation Rules**:
- `task_id` must follow pattern: T\d{3}
- `test_file_path` must exist and contain valid test code
- `validation_criteria` must be non-empty for task completion
- `prerequisite_tests` must reference existing test files
- `completion_gate` defaults to true

**Relationships**:
- References one or more Test Cases
- Belongs to one Workflow State
- Maps to implementation tasks in tasks.md

### Workflow State
**Purpose**: Current position in the specify → tests → plan → task sequence with validation gates

**Attributes**:
- `feature_branch`: String - Git branch name (e.g., "001-feature-name")
- `current_phase`: Enum (specify, tests, plan, task, implementation) - Current workflow position
- `completed_phases`: Array[String] - Successfully completed phases
- `validation_gates`: Object - Status of each workflow gate
- `artifact_inventory`: Array[String] - List of generated artifacts
- `last_updated`: DateTime - Most recent state change timestamp
- `error_state`: Boolean - Whether workflow is in error condition
- `recovery_actions`: Array[String] - Available recovery options if in error

**Validation Rules**:
- `feature_branch` must match pattern: \d{3}-[a-z-]+
- `current_phase` must be valid workflow phase
- `completed_phases` must be in correct sequential order
- `validation_gates` must include all required gates for current phase
- `error_state` triggers when validation gates fail

**State Transitions**:
- specify → tests (when spec.md exists and is valid)
- tests → plan (when test artifacts generated and validated)
- plan → task (when plan.md exists and references tests)
- task → implementation (when tasks.md exists with test mappings)

**Relationships**:
- Contains multiple Test Artifacts
- Contains multiple Task-Test Mappings
- Maps to git branch and feature directory

## Entity Relationships

```
Workflow State (1) ──────── (n) Test Artifact
       │                           │
       │                           │
       └─── (n) Task-Test Mapping  │
                     │              │
                     └──── (n) ─────┘
                           │
                    Test Case (n)
                           │
                           │
                Contract Specification (1)
```

## Data Storage

### File-Based Storage
- **Workflow State**: Stored in `.specify/state/{branch-name}.json`
- **Test Artifacts**: Stored as generated test files in `tests/` directory
- **Test Cases**: Embedded in test files as structured comments and code
- **Contract Specifications**: Stored in `contracts/` directory as OpenAPI files
- **Task-Test Mappings**: Stored in `tasks.md` as structured markdown

### Persistence Strategy
- **Atomic Updates**: All state changes written atomically to prevent corruption
- **Version Control**: Git provides versioning and recovery for all artifacts
- **Backup**: State files backed up before major phase transitions
- **Recovery**: Failed operations can be rolled back to last known good state

## Validation and Constraints

### Business Rules
1. **Sequential Phase Enforcement**: Cannot skip workflow phases
2. **Test-First Requirement**: Tests must exist before implementation tasks
3. **Traceability Requirement**: All tests must trace back to functional requirements
4. **Completion Gates**: All tests must pass before phase transition

### Data Integrity
1. **Reference Integrity**: All foreign key references must be valid
2. **File System Consistency**: All file paths must exist and be accessible
3. **Schema Validation**: All JSON data must validate against defined schemas
4. **Git Consistency**: Workflow state must match git branch and commit state

This data model supports the enhanced workflow while maintaining compatibility with existing Specify framework patterns.