#!/usr/bin/env bash
# Enhanced Task Prerequisites Checker
# Validates prerequisites and generates tasks with test mappings
set -euo pipefail

# Script directory and utilities
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git rev-parse --show-toplevel)"

# Source common utilities
if [[ -f "$SCRIPT_DIR/common.sh" ]]; then
    source "$SCRIPT_DIR/common.sh"
fi

# Source workflow validation
if [[ -f "$SCRIPT_DIR/validate-workflow.sh" ]]; then
    source "$SCRIPT_DIR/validate-workflow.sh"
fi

# Parse arguments
JSON_MODE=false
for arg in "$@"; do
    case "$arg" in
        --json)
            JSON_MODE=true
            ;;
        --help|-h)
            echo "Usage: $0 [--json]"
            echo "Enhanced task prerequisite checking with test mappings"
            exit 0
            ;;
    esac
done

# Get current feature directory
FEATURE_DIR="${PWD}"
if [[ ! -f "$FEATURE_DIR/spec.md" ]]; then
    echo "ERROR: No spec.md found in current directory. Run from feature directory." >&2
    exit 1
fi

# Required files
SPEC_FILE="$FEATURE_DIR/spec.md"
PLAN_FILE="$FEATURE_DIR/plan.md"
TASKS_FILE="$FEATURE_DIR/tasks.md"

# Check prerequisites
check_prerequisites() {
    local errors=0
    local warnings=0

    # Always require spec.md
    if [[ ! -f "$SPEC_FILE" ]]; then
        echo "ERROR: spec.md not found in $FEATURE_DIR" >&2
        echo "Run /specify first." >&2
        ((errors++))
    fi

    # Determine workflow type
    local workflow_type="test-driven"
    if [[ -f "$SPEC_FILE" ]] && ! grep -q "## Requirements.*(mandatory)" "$SPEC_FILE" 2>/dev/null; then
        workflow_type="legacy"
    fi

    # Check plan prerequisites
    if [[ ! -f "$PLAN_FILE" ]]; then
        echo "ERROR: plan.md not found in $FEATURE_DIR" >&2
        echo "Run /plan first." >&2
        ((errors++))
    fi

    # For test-driven workflow, require test artifacts
    if [[ "$workflow_type" == "test-driven" ]]; then
        local tests_dir="$FEATURE_DIR/tests"
        if [[ ! -d "$tests_dir" ]] || [[ ! -d "$tests_dir/contract" ]] || [[ ! -d "$tests_dir/integration" ]] || [[ ! -d "$tests_dir/unit" ]]; then
            echo "ERROR: Test artifacts not found" >&2
            echo "Run /tests first for test-driven workflow." >&2
            ((errors++))
        fi
    fi

    return $errors
}

# Generate tasks with test mappings
generate_enhanced_tasks() {
    local feature_dir="$1"
    local workflow_type="$2"

    # Extract feature name and info
    local feature_name
    feature_name=$(basename "$feature_dir")

    local feature_title
    feature_title=$(grep -m1 "^# " "$SPEC_FILE" | sed 's/^# //' || echo "$feature_name")

    # Create tasks file header
    cat > "$TASKS_FILE" << EOF
# Implementation Tasks: $feature_title

**Generated**: $(date '+%Y-%m-%d %H:%M:%S')
**Workflow Type**: $workflow_type
**Source**: $(basename "$SPEC_FILE"), $(basename "$PLAN_FILE")

EOF

    if [[ "$workflow_type" == "test-driven" ]]; then
        cat >> "$TASKS_FILE" << EOF
## Test-Driven Implementation

⚠️ **CRITICAL**: All tests must FAIL before starting implementation (TDD Red phase)

### Test Integration Strategy

This implementation follows a test-first approach:
1. **Red Phase**: Confirm tests fail
2. **Green Phase**: Write minimal code to pass tests
3. **Refactor Phase**: Improve code while maintaining test coverage

EOF
    fi

    # Generate tasks based on functional requirements
    local task_counter=1

    cat >> "$TASKS_FILE" << EOF
## Phase 1: Setup & Environment

EOF

    if [[ "$workflow_type" == "test-driven" ]]; then
        cat >> "$TASKS_FILE" << EOF
- [ ] T$(printf "%03d" $((task_counter++))): Verify all generated tests fail (TDD Red phase)
  - **Test Files**:
$(find "$feature_dir/tests" -name "*.py" -type f | sort | sed 's/^/    - /')
  - **Expected**: All tests should fail initially
  - **Command**: \`pytest tests/ -v\`

EOF
    fi

    cat >> "$TASKS_FILE" << EOF
- [ ] T$(printf "%03d" $((task_counter++))): Set up development environment
  - **Dependencies**: Install required packages and tools
  - **Configuration**: Environment setup and configuration files

## Phase 2: Core Implementation

EOF

    # Extract functional requirements and create tasks
    if grep -q "FR-" "$SPEC_FILE"; then
        local requirements
        requirements=$(grep -E "FR-[0-9]{3}" "$SPEC_FILE" || true)

        if [[ -n "$requirements" ]]; then
            echo "$requirements" | while IFS= read -r requirement; do
                if [[ -n "$requirement" ]]; then
                    local req_text
                    req_text=$(echo "$requirement" | sed 's/^[[:space:]]*//' | sed 's/[*-] //')

                    # Create task for this requirement
                    cat >> "$TASKS_FILE" << EOF
- [ ] T$(printf "%03d" $((task_counter++))): Implement $req_text
EOF

                    # Add test mapping if test-driven
                    if [[ "$workflow_type" == "test-driven" ]]; then
                        cat >> "$TASKS_FILE" << EOF
  - **Tests**: Run specific tests to verify implementation
  - **Success Criteria**: Related tests pass
EOF
                    fi

                    echo "" >> "$TASKS_FILE"
                fi
            done
        fi
    else
        # Generic tasks for specifications without clear requirements
        cat >> "$TASKS_FILE" << EOF
- [ ] T$(printf "%03d" $((task_counter++))): Implement core functionality
  - **Description**: Main feature implementation

- [ ] T$(printf "%03d" $((task_counter++))): Add error handling and validation
  - **Description**: Robust error handling and input validation

- [ ] T$(printf "%03d" $((task_counter++))): Implement business logic
  - **Description**: Core business rules and logic

EOF
    fi

    # Add integration and testing phase
    cat >> "$TASKS_FILE" << EOF
## Phase 3: Integration & Testing

- [ ] T$(printf "%03d" $((task_counter++))): Integration testing
EOF

    if [[ "$workflow_type" == "test-driven" ]]; then
        cat >> "$TASKS_FILE" << EOF
  - **Verify**: All generated tests pass
  - **Command**: \`pytest tests/integration/ -v\`
EOF
    else
        cat >> "$TASKS_FILE" << EOF
  - **Action**: Write and run integration tests
EOF
    fi

    cat >> "$TASKS_FILE" << EOF

- [ ] T$(printf "%03d" $((task_counter++))): End-to-end validation
  - **Verify**: Complete user workflows function correctly

## Phase 4: Finalization

- [ ] T$(printf "%03d" $((task_counter++))): Code review and cleanup
  - **Action**: Review code quality and refactor if needed

- [ ] T$(printf "%03d" $((task_counter++))): Documentation updates
  - **Action**: Update relevant documentation

- [ ] T$(printf "%03d" $((task_counter++))): Performance validation
  - **Action**: Verify performance meets requirements

EOF

    if [[ "$workflow_type" == "test-driven" ]]; then
        cat >> "$TASKS_FILE" << EOF
## Test Coverage Verification

**Final Check**: Run complete test suite to ensure all tests pass:

\`\`\`bash
# Run all tests
pytest tests/ -v

# Check test coverage
pytest --cov=. tests/
\`\`\`

**Expected Result**:
- All tests pass ✅
- Good test coverage (>80%)
- No failing edge cases

EOF
    fi

    # Add parallel execution recommendations
    analyze_parallel_opportunities

    echo "Enhanced tasks generated: $TASKS_FILE"
}

# Analyze and mark parallel task opportunities
analyze_parallel_opportunities() {
    cat >> "$TASKS_FILE" << EOF
## Parallel Execution Opportunities

Tasks that can be executed simultaneously:

### Independent Component Tasks [P]

The following tasks operate on different components/files and can be run in parallel:

EOF

    # For now, add placeholder - in full implementation this would analyze dependencies
    cat >> "$TASKS_FILE" << EOF
- UI components development [P]
- API endpoint implementation [P]
- Data model implementation [P]
- Utility functions implementation [P]

### Task Agent Parallel Execution

To execute multiple tasks simultaneously using Task agents:

\`\`\`
Launch Task agents in parallel for independent components:
- Task agent 1: UI implementation
- Task agent 2: API development
- Task agent 3: Data layer
\`\`\`

**Note**: Only execute parallel tasks after confirming no file conflicts exist.

EOF
}

# Main execution
main() {
    # Check prerequisites
    if ! check_prerequisites; then
        if $JSON_MODE; then
            echo '{"error": "prerequisites_failed", "success": false}' >&2
        fi
        exit 1
    fi

    # Determine workflow type
    local workflow_type="test-driven"
    if ! grep -q "## Requirements.*(mandatory)" "$SPEC_FILE" 2>/dev/null; then
        workflow_type="legacy"
    fi

    # Generate enhanced tasks
    generate_enhanced_tasks "$FEATURE_DIR" "$workflow_type"

    # Gather available documentation
    local docs=()
    [[ -f "$FEATURE_DIR/research.md" ]] && docs+=("research.md")
    [[ -f "$FEATURE_DIR/data-model.md" ]] && docs+=("data-model.md")
    [[ -d "$FEATURE_DIR/contracts" ]] && [[ -n "$(ls -A "$FEATURE_DIR/contracts" 2>/dev/null)" ]] && docs+=("contracts/")
    [[ -f "$FEATURE_DIR/quickstart.md" ]] && docs+=("quickstart.md")

    # Output results
    if $JSON_MODE; then
        local json_docs
        json_docs=$(printf '"%s",' "${docs[@]}")
        json_docs="[${json_docs%,}]"

        cat << EOF
{
    "success": true,
    "feature_dir": "$FEATURE_DIR",
    "workflow_type": "$workflow_type",
    "tasks_file": "$TASKS_FILE",
    "available_docs": $json_docs,
    "test_integration": $([ "$workflow_type" == "test-driven" ] && echo true || echo false)
}
EOF
    else
        echo "✅ Enhanced task generation completed"
        echo "📋 Tasks file: $(basename "$TASKS_FILE")"
        echo "📁 Feature directory: $FEATURE_DIR"
        echo "🔄 Workflow type: $workflow_type"

        if [[ ${#docs[@]} -gt 0 ]]; then
            echo ""
            echo "📚 Available documentation:"
            for doc in "${docs[@]}"; do
                echo "  - $doc"
            done
        fi

        if [[ "$workflow_type" == "test-driven" ]]; then
            echo ""
            echo "⚠️  Test-driven workflow: Verify tests fail before implementing"
        fi
    fi
}

# Execute main function
main
