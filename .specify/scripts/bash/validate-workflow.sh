#!/usr/bin/env bash
# Workflow Validation Utility
# Validate workflow state and enforce sequence: specify → tests → plan → task
set -euo pipefail

# Script configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git rev-parse --show-toplevel)"

# Workflow phases in correct order
WORKFLOW_PHASES=("specify" "tests" "plan" "task" "implementation")

show_help() {
    cat << EOF
Usage: $(basename "$0") [OPTIONS] [FEATURE_DIR]

Validate workflow state and enforce proper sequence.

ARGUMENTS:
    FEATURE_DIR      Feature directory to validate (default: current feature)

OPTIONS:
    --json           Output results in JSON format
    --check-phase    Check if specific phase is complete
    --next-phase     Show next allowed phase
    --reset          Reset workflow state (use with caution)
    --help, -h       Show this help message

WORKFLOW PHASES:
    specify          Feature specification exists and is valid
    tests            Test artifacts generated from specification
    plan             Implementation plan incorporates test artifacts
    task             Tasks generated with test requirements
    implementation   Tasks executed and feature implemented

EXAMPLES:
    $(basename "$0")                          # Validate current feature
    $(basename "$0") /path/to/feature/dir     # Validate specific feature
    $(basename "$0") --check-phase tests     # Check if tests phase complete
    $(basename "$0") --next-phase           # Show next allowed command

EXIT CODES:
    0    Workflow state is valid
    1    Invalid arguments or feature directory
    2    Workflow sequence violation
    3    Missing required files for current phase
EOF
}

# Parse command line arguments
parse_args() {
    JSON_MODE=false
    CHECK_PHASE=""
    NEXT_PHASE=false
    RESET_STATE=false
    FEATURE_DIR=""

    while [[ $# -gt 0 ]]; do
        case $1 in
            --json)
                JSON_MODE=true
                shift
                ;;
            --check-phase)
                CHECK_PHASE="$2"
                shift 2
                ;;
            --next-phase)
                NEXT_PHASE=true
                shift
                ;;
            --reset)
                RESET_STATE=true
                shift
                ;;
            --help|-h)
                show_help
                exit 0
                ;;
            -*)
                echo "Error: Unknown option $1" >&2
                show_help
                exit 1
                ;;
            *)
                if [[ -z "$FEATURE_DIR" ]]; then
                    FEATURE_DIR="$1"
                else
                    echo "Error: Too many arguments" >&2
                    show_help
                    exit 1
                fi
                shift
                ;;
        esac
    done

    # Determine feature directory if not provided
    if [[ -z "$FEATURE_DIR" ]]; then
        FEATURE_DIR=$(determine_current_feature)
    fi

    # Validate feature directory exists
    if [[ ! -d "$FEATURE_DIR" ]]; then
        echo "Error: Feature directory not found: $FEATURE_DIR" >&2
        exit 1
    fi
}

# Determine current feature from git branch or current directory
determine_current_feature() {
    local current_branch
    current_branch=$(git branch --show-current 2>/dev/null || echo "")

    if [[ "$current_branch" =~ ^[0-9]{3}- ]]; then
        # On a feature branch - find corresponding spec directory
        local feature_dir="$REPO_ROOT/specs/$current_branch"
        if [[ -d "$feature_dir" ]]; then
            echo "$feature_dir"
            return 0
        fi
    fi

    # Look for spec directory in current path
    local current_dir="$PWD"
    while [[ "$current_dir" != "/" && "$current_dir" != "$REPO_ROOT" ]]; do
        if [[ "$(basename "$(dirname "$current_dir")")" == "specs" ]]; then
            echo "$current_dir"
            return 0
        fi
        current_dir=$(dirname "$current_dir")
    done

    echo "Error: Cannot determine current feature. Run from feature directory or specify path." >&2
    exit 1
}

# Check if a specific file exists and is valid
validate_file() {
    local file_path="$1"
    local file_type="$2"

    if [[ ! -f "$file_path" ]]; then
        return 1
    fi

    case "$file_type" in
        spec)
            # Validate specification has functional requirements
            grep -q "FR-[0-9]" "$file_path" 2>/dev/null
            ;;
        tests)
            # Validate tests summary exists and has content
            [[ -s "$file_path" ]]
            ;;
        plan)
            # Validate plan has technical context and phases
            grep -q "Technical Context" "$file_path" 2>/dev/null
            ;;
        tasks)
            # Validate tasks has numbered tasks
            grep -q "T[0-9]" "$file_path" 2>/dev/null
            ;;
        *)
            # Default: just check file exists and is non-empty
            [[ -s "$file_path" ]]
            ;;
    esac
}

# Validate workflow state (main validation function expected by tests)
validate_workflow_state() {
    local feature_dir="$1"
    local output_json=false

    # Check if --json flag is provided
    shift
    while [[ $# -gt 0 ]]; do
        case $1 in
            --json)
                output_json=true
                ;;
        esac
        shift
    done

    if [[ ! -d "$feature_dir" ]]; then
        echo "Error: Feature directory not found: $feature_dir" >&2
        return 1
    fi

    local current_phase
    local next_phase
    local next_command
    local workflow_valid=true
    local completed_phases=()

    # Determine workflow type (test-driven vs legacy)
    local workflow_type="test-driven"
    if [[ -f "$feature_dir/spec.md" ]]; then
        if ! grep -q "## Requirements.*(mandatory)" "$feature_dir/spec.md" 2>/dev/null; then
            workflow_type="legacy"
        fi
    fi

    # Get current phase
    current_phase=$(get_workflow_state "$feature_dir")

    # Build completed phases array
    for phase in "${WORKFLOW_PHASES[@]}"; do
        if check_phase_complete "$feature_dir" "$phase"; then
            completed_phases+=("$phase")
        else
            break
        fi
    done

    # Determine next phase
    next_phase=$(get_next_phase "$current_phase")
    next_command=$(get_next_command "$next_phase")

    # Special handling for ready state
    if [[ "$current_phase" == "task" ]] && [[ ${#completed_phases[@]} -ge 4 ]]; then
        current_phase="ready"
    fi

    if $output_json; then
        echo "{"
        echo "  \"feature_dir\": \"$feature_dir\","
        echo "  \"feature_name\": \"$(basename "$feature_dir")\","
        echo "  \"current_phase\": \"$current_phase\","
        echo "  \"next_phase\": \"$next_phase\","
        echo "  \"next_command\": \"$next_command\","
        echo "  \"workflow_valid\": $workflow_valid,"
        echo "  \"workflow_type\": \"$workflow_type\","
        echo -n "  \"completed_phases\": ["
        local first=true
        for phase in "${completed_phases[@]}"; do
            if [[ "$first" == "true" ]]; then
                first=false
            else
                echo -n ", "
            fi
            echo -n "\"$phase\""
        done
        echo "]"
        echo "}"
    else
        echo "Current Phase: $current_phase"
        echo "Next Phase: $next_phase"
        echo "Next Command: $next_command"
        echo "Workflow Valid: $workflow_valid"
    fi
}

# Check workflow phase (specific function expected by tests)
check_workflow_phase() {
    local feature_dir="$1"
    local required_phase="$2"

    if [[ ! -d "$feature_dir" ]]; then
        echo "Error: Feature directory not found: $feature_dir" >&2
        return 1
    fi

    local current_phase
    current_phase=$(get_workflow_state "$feature_dir")

    # Validate workflow sequence
    validate_workflow_sequence "$feature_dir" "$required_phase"
}

# Get next workflow command (specific function expected by tests)
get_next_workflow_command() {
    local feature_dir="$1"

    if [[ ! -d "$feature_dir" ]]; then
        echo "Error: Feature directory not found: $feature_dir" >&2
        return 1
    fi

    local current_phase
    local next_phase

    current_phase=$(get_workflow_state "$feature_dir")
    next_phase=$(get_next_phase "$current_phase")

    get_next_command "$next_phase"
}

# Check if a specific phase is complete
check_phase_complete() {
    local feature_dir="$1"
    local phase="$2"

    case "$phase" in
        specify)
            validate_file "$feature_dir/spec.md" "spec"
            ;;
        tests)
            # Check for both test artifacts summary and actual test directories
            [[ -d "$feature_dir/tests" ]] && \
            [[ -d "$feature_dir/tests/contract" ]] && \
            [[ -d "$feature_dir/tests/integration" ]] && \
            [[ -d "$feature_dir/tests/unit" ]]
            ;;
        plan)
            validate_file "$feature_dir/plan.md" "plan"
            ;;
        task)
            validate_file "$feature_dir/tasks.md" "tasks"
            ;;
        implementation)
            # Check if most tasks are completed (implementation exists)
            if [[ -f "$feature_dir/tasks.md" ]]; then
                # This is a placeholder - actual implementation would check git commits
                # or specific implementation files
                return 1  # Not implemented yet
            else
                return 1
            fi
            ;;
        *)
            echo "Error: Unknown phase: $phase" >&2
            return 1
            ;;
    esac
}

# Get current workflow state
get_workflow_state() {
    local feature_dir="$1"
    local current_phase=""
    local completed_phases=()

    # Check each phase in order
    for phase in "${WORKFLOW_PHASES[@]}"; do
        if check_phase_complete "$feature_dir" "$phase"; then
            completed_phases+=("$phase")
            current_phase="$phase"
        else
            break
        fi
    done

    # If no phases complete, check if we're in initial state
    if [[ ${#completed_phases[@]} -eq 0 ]]; then
        if [[ -f "$feature_dir/spec.md" ]]; then
            current_phase="specify"
        else
            current_phase="none"
        fi
    fi

    echo "$current_phase"
}

# Get next allowed phase
get_next_phase() {
    local current_phase="$1"

    for i in "${!WORKFLOW_PHASES[@]}"; do
        if [[ "${WORKFLOW_PHASES[$i]}" == "$current_phase" ]]; then
            local next_index=$((i + 1))
            if [[ $next_index -lt ${#WORKFLOW_PHASES[@]} ]]; then
                echo "${WORKFLOW_PHASES[$next_index]}"
                return 0
            else
                echo "complete"
                return 0
            fi
        fi
    done

    # If current phase not found, assume we're at the beginning
    echo "specify"
}

# Get recommended command for next phase
get_next_command() {
    local next_phase="$1"

    case "$next_phase" in
        specify)
            echo "/specify"
            ;;
        tests)
            echo "/tests"
            ;;
        plan)
            echo "/plan"
            ;;
        task)
            echo "/task"
            ;;
        implementation)
            echo "Execute tasks from tasks.md"
            ;;
        complete)
            echo "Feature implementation complete"
            ;;
        *)
            echo "Unknown phase: $next_phase"
            ;;
    esac
}

# Validate workflow sequence
validate_workflow_sequence() {
    local feature_dir="$1"
    local required_phase="$2"

    local current_phase
    current_phase=$(get_workflow_state "$feature_dir")

    # Find position of current and required phases
    local current_pos=-1
    local required_pos=-1

    for i in "${!WORKFLOW_PHASES[@]}"; do
        if [[ "${WORKFLOW_PHASES[$i]}" == "$current_phase" ]]; then
            current_pos=$i
        fi
        if [[ "${WORKFLOW_PHASES[$i]}" == "$required_phase" ]]; then
            required_pos=$i
        fi
    done

    # Check if trying to skip phases
    if [[ $required_pos -gt $((current_pos + 1)) ]]; then
        local next_phase="${WORKFLOW_PHASES[$((current_pos + 1))]}"
        local next_command
        next_command=$(get_next_command "$next_phase")

        echo "Error: Cannot skip workflow phases" >&2
        echo "Current phase: $current_phase" >&2
        echo "Next required phase: $next_phase" >&2
        echo "Run: $next_command" >&2
        return 2
    fi

    return 0
}

# Reset workflow state (dangerous)
reset_workflow_state() {
    local feature_dir="$1"

    echo "Warning: Resetting workflow state for $(basename "$feature_dir")" >&2
    echo "This will remove generated files: tests.md, plan.md, tasks.md" >&2
    read -p "Are you sure? (y/N): " -n 1 -r
    echo

    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -f "$feature_dir/tests.md"
        rm -f "$feature_dir/plan.md"
        rm -f "$feature_dir/tasks.md"
        rm -rf "$feature_dir/tests"
        rm -rf "$feature_dir/contracts"
        echo "Workflow state reset. Only spec.md remains."
    else
        echo "Reset cancelled."
    fi
}

# Generate validation report
generate_report() {
    local feature_dir="$1"
    local current_phase
    local next_phase
    local next_command

    current_phase=$(get_workflow_state "$feature_dir")
    next_phase=$(get_next_phase "$current_phase")
    next_command=$(get_next_command "$next_phase")

    if $JSON_MODE; then
        cat << EOF
{
    "feature_dir": "$feature_dir",
    "feature_name": "$(basename "$feature_dir")",
    "current_phase": "$current_phase",
    "next_phase": "$next_phase",
    "next_command": "$next_command",
    "workflow_valid": true,
    "completed_phases": [
EOF
        # List completed phases
        local first=true
        for phase in "${WORKFLOW_PHASES[@]}"; do
            if check_phase_complete "$feature_dir" "$phase"; then
                if [[ "$first" == "true" ]]; then
                    first=false
                else
                    echo ","
                fi
                echo -n "        \"$phase\""
            else
                break
            fi
        done
        echo ""
        echo "    ]"
        echo "}"
    else
        echo "📋 Workflow Validation Report"
        echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        echo "Feature: $(basename "$feature_dir")"
        echo "Current Phase: $current_phase"
        echo "Next Phase: $next_phase"
        echo "Next Command: $next_command"
        echo ""
        echo "Phase Status:"
        for phase in "${WORKFLOW_PHASES[@]}"; do
            if check_phase_complete "$feature_dir" "$phase"; then
                echo "  ✅ $phase"
            elif [[ "$phase" == "$next_phase" ]]; then
                echo "  ⏳ $phase (next)"
            else
                echo "  ⏸️  $phase (pending)"
            fi
        done
    fi
}

# Main validation function
main() {
    parse_args "$@"

    # Handle special operations
    if $RESET_STATE; then
        reset_workflow_state "$FEATURE_DIR"
        return 0
    fi

    if [[ -n "$CHECK_PHASE" ]]; then
        if check_phase_complete "$FEATURE_DIR" "$CHECK_PHASE"; then
            if $JSON_MODE; then
                echo '{"phase_complete": true}'
            else
                echo "✅ Phase '$CHECK_PHASE' is complete"
            fi
            exit 0
        else
            if $JSON_MODE; then
                echo '{"phase_complete": false}'
            else
                echo "❌ Phase '$CHECK_PHASE' is not complete"
            fi
            exit 3
        fi
    fi

    if $NEXT_PHASE; then
        local current_phase
        local next_phase
        local next_command

        current_phase=$(get_workflow_state "$FEATURE_DIR")
        next_phase=$(get_next_phase "$current_phase")
        next_command=$(get_next_command "$next_phase")

        if $JSON_MODE; then
            echo "{\"next_phase\": \"$next_phase\", \"next_command\": \"$next_command\"}"
        else
            echo "Next phase: $next_phase"
            echo "Run: $next_command"
        fi
        return 0
    fi

    # Generate full validation report
    generate_report "$FEATURE_DIR"
}

# Execute main function with all arguments
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi