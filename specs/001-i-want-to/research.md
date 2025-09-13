# Research Findings: Test-Driven Spec-Kit Workflow Enhancement

**Feature**: Test-Driven Spec-Kit Workflow Enhancement
**Research Date**: 2025-09-13
**Purpose**: Technical decisions for implementing specify → tests → plan → task workflow

## JSON Parsing for Cross-Platform CLI Tools

### Decision: jq for JSON Processing
**Rationale**:
- Pre-installed on macOS 15+, universally available on Linux
- Zero runtime dependencies, single static binary
- Battle-tested performance and reliability
- Excellent error handling capabilities

**Implementation**:
```bash
parse_json() {
    local json_file="$1"
    local query="$2"

    if ! jq empty "$json_file" 2>/dev/null; then
        echo "Error: Invalid JSON in $json_file" >&2
        return 1
    fi

    jq -r "$query" "$json_file" 2>/dev/null || {
        echo "Error: Failed to parse JSON query: $query" >&2
        return 1
    }
}
```

**Alternatives Considered**:
- `gojq`: Better error messages but additional dependency
- `Python one-liners`: Platform dependency concerns
- `JSON.sh`: Pure bash but limited functionality

## Markdown Template Processing

### Decision: sed + AWK with Validation
**Rationale**:
- Native bash tools, no external dependencies
- Excellent performance with `LC_ALL=C` optimization
- Robust error handling and template validation
- Preserves markdown formatting including code blocks

**Implementation**:
```bash
process_template() {
    local template="$1"
    local output="$2"

    # Validate template structure
    validate_template "$template" || return 1

    # Process with markdown-aware substitution
    LC_ALL=C sed -e "s/%TITLE%/${TITLE}/g" \
                 -e "s/%AUTHOR%/${AUTHOR}/g" \
                 -e "s/%DATE%/$(date '+%Y-%m-%d')/g" \
                 "$template" > "$output"
}
```

**Alternatives Considered**:
- `envsubst`: Simple but less control over validation
- `jinja2`: Powerful but external Python dependency
- Manual string replacement: Risk of formatting corruption

## Workflow Validation Patterns

### Decision: File-Based State + Branch Validation
**Rationale**:
- Follows existing Specify framework patterns
- Git branch provides natural workflow isolation
- File presence enables clear prerequisite checking
- Supports recovery and partial state restoration

**Implementation**:
```bash
validate_workflow_state() {
    local feature_dir="$1"
    local required_files=("spec.md")

    # Check for test artifacts if in post-tests phase
    if [[ -f "$feature_dir/tests.md" ]]; then
        required_files+=("tests.md")
    fi

    for file in "${required_files[@]}"; do
        if [[ ! -f "$feature_dir/$file" ]]; then
            echo "ERROR: Missing required file: $file"
            echo "Run the appropriate command to generate it."
            return 1
        fi
    done
}
```

**Alternatives Considered**:
- Database state tracking: Overkill for file-based workflows
- Memory-only state: Lost on process restart
- External service: Adds unnecessary complexity

## Test Generation Approaches

### Decision: Template-Driven with GWT Automation
**Rationale**:
- Specification-driven ensures traceability to requirements
- Given-When-Then format standardizes test structure
- Template approach enables consistent test organization
- Supports multiple test types (contract, integration, unit)

**Implementation Strategy**:
```bash
generate_tests_from_spec() {
    local spec_file="$1"
    local output_dir="$2"

    # Extract functional requirements
    local requirements=$(grep -E "FR-[0-9]+" "$spec_file")

    # Generate test files by type
    generate_contract_tests "$requirements" "$output_dir/contract/"
    generate_integration_tests "$spec_file" "$output_dir/integration/"
    generate_unit_tests "$requirements" "$output_dir/unit/"
}
```

**Test Artifact Organization**:
```
tests/
├── contract/              # API boundary validation
│   ├── test_commands_tests.py     # /tests command contract
│   ├── test_commands_plan.py      # Enhanced /plan command
│   └── test_commands_task.py      # Enhanced /task command
├── integration/           # End-to-end workflows
│   ├── test_complete_workflow.py  # specify→tests→plan→task
│   └── test_backward_compatibility.py
└── unit/                  # Component isolation
    ├── test_test_generator.py     # Test generation logic
    ├── test_workflow_validator.py # Sequence validation
    └── test_template_processor.py # Template processing
```

**Alternatives Considered**:
- Code generation: More complex, less maintainable
- Manual test creation: Inconsistent, error-prone
- Property-based testing: Overkill for workflow validation

## Technology Stack Summary

### Core Technologies
- **Language**: Bash 4+ for scripting, Python 3.11+ for test generation
- **JSON Processing**: jq 1.7+ for parsing and validation
- **Template Processing**: sed/awk with markdown preservation
- **Testing Framework**: pytest for generated test execution
- **Validation**: JSON Schema for contract validation

### Dependencies
- **Required**: git, jq, sed, awk (standard Unix tools)
- **Optional**: python3 + pytest (for test execution)
- **Platform**: macOS 12+, Linux (Ubuntu 20.04+)

### Performance Characteristics
- **JSON parsing**: Sub-10ms for typical CLI JSON files
- **Template processing**: Sub-50ms for markdown templates
- **Workflow validation**: Sub-100ms for state checking
- **Test generation**: 1-2 seconds for complete test suite

## Implementation Roadmap

### Phase 1: Core Infrastructure
1. JSON parsing utilities with error handling
2. Template processing with markdown preservation
3. Workflow state validation framework

### Phase 2: Test Generation
1. Contract test generation from functional requirements
2. Integration test generation from user scenarios
3. Unit test generation from entity definitions

### Phase 3: Command Integration
1. `/tests` command implementation
2. Enhanced `/plan` command with test references
3. Enhanced `/task` command with test attachments

### Phase 4: Quality Assurance
1. Comprehensive validation and error handling
2. Backward compatibility testing
3. Performance optimization and documentation

## Risk Mitigation

### Technical Risks
- **JSON parsing failures**: Comprehensive validation before processing
- **Template corruption**: Backup and rollback mechanisms
- **State inconsistency**: Atomic operations with cleanup

### Compatibility Risks
- **Platform differences**: Standardize on POSIX-compliant tools
- **Version dependencies**: Document minimum requirements clearly
- **Backward compatibility**: Maintain existing workflow for non-test features

This research provides the technical foundation for implementing a robust, test-driven enhancement to the Specify framework workflow.