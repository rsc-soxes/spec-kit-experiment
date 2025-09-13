#!/usr/bin/env bash
# Test Generation Infrastructure Script
# Generate comprehensive test artifacts from feature specifications
set -euo pipefail

# Script directory for sourcing utilities
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git rev-parse --show-toplevel)"

# Source common utilities (will be available after T003)
if [[ -f "$SCRIPT_DIR/common.sh" ]]; then
    source "$SCRIPT_DIR/common.sh"
fi

# Default configuration
DEFAULT_TEST_TYPES=("contract" "integration" "unit")
TEMPLATE_DIR="$REPO_ROOT/.specify/templates/tests"

show_help() {
    cat << EOF
Usage: $(basename "$0") [OPTIONS] SPEC_FILE_PATH OUTPUT_DIR

Generate comprehensive test artifacts from feature specifications.

ARGUMENTS:
    SPEC_FILE_PATH    Absolute path to feature specification (spec.md)
    OUTPUT_DIR        Directory where test artifacts will be generated

OPTIONS:
    --json           Output results in JSON format
    --test-types     Comma-separated list of test types (contract,integration,unit)
    --format         Output format: json, markdown, both (default: both)
    --validate       Validate specification before generating tests
    --help, -h       Show this help message

EXAMPLES:
    $(basename "$0") /path/to/specs/001-feature/spec.md /path/to/specs/001-feature
    $(basename "$0") --json --test-types contract,unit /path/to/spec.md /output/dir

EXIT CODES:
    0    Success - test artifacts generated
    1    Invalid arguments or missing files
    2    Specification too vague for test generation
    3    Test generation failed due to system error
EOF
}

# Parse command line arguments
parse_args() {
    JSON_MODE=false
    TEST_TYPES=("${DEFAULT_TEST_TYPES[@]}")
    OUTPUT_FORMAT="both"
    VALIDATE_SPEC=false
    SPEC_FILE=""
    OUTPUT_DIR=""

    while [[ $# -gt 0 ]]; do
        case $1 in
            --json)
                JSON_MODE=true
                shift
                ;;
            --test-types)
                IFS=',' read -ra TEST_TYPES <<< "$2"
                shift 2
                ;;
            --format)
                OUTPUT_FORMAT="$2"
                shift 2
                ;;
            --validate)
                VALIDATE_SPEC=true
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
                if [[ -z "$SPEC_FILE" ]]; then
                    SPEC_FILE="$1"
                elif [[ -z "$OUTPUT_DIR" ]]; then
                    OUTPUT_DIR="$1"
                else
                    echo "Error: Too many arguments" >&2
                    show_help
                    exit 1
                fi
                shift
                ;;
        esac
    done

    # Validate required arguments
    if [[ -z "$SPEC_FILE" || -z "$OUTPUT_DIR" ]]; then
        echo "Error: SPEC_FILE_PATH and OUTPUT_DIR are required" >&2
        show_help
        exit 1
    fi

    # Validate file exists
    if [[ ! -f "$SPEC_FILE" ]]; then
        echo "Error: Specification file not found: $SPEC_FILE" >&2
        exit 1
    fi

    # Ensure output directory exists
    mkdir -p "$OUTPUT_DIR"
}

# Extract functional requirements from specification
extract_functional_requirements() {
    local spec_file="$1"
    local output_json=false

    # Check for --json flag
    if [[ "${2:-}" == "--json" ]]; then
        output_json=true
    fi

    if [[ ! -f "$spec_file" ]]; then
        echo "Error: Specification file not found: $spec_file" >&2
        return 1
    fi

    # Extract FR-XXX requirements
    local requirements=()
    while IFS= read -r line; do
        if [[ "$line" =~ FR-([0-9]{3}):(.*) ]]; then
            local req_id="FR-${BASH_REMATCH[1]}"
            local req_desc="${BASH_REMATCH[2]}"
            req_desc=$(echo "$req_desc" | sed 's/^[[:space:]]*//' | sed 's/[[:space:]]*$//')

            if $output_json; then
                requirements+=("{\"id\": \"$req_id\", \"description\": \"$req_desc\"}")
            else
                requirements+=("$req_id: $req_desc")
            fi
        fi
    done < "$spec_file"

    if [[ ${#requirements[@]} -eq 0 ]]; then
        echo "Warning: No functional requirements found in specification" >&2
        return 1
    fi

    if $output_json; then
        echo "[$(IFS=','; echo "${requirements[*]}")]"
    else
        printf '%s\n' "${requirements[@]}"
    fi
}

# Parse acceptance scenarios into JSON format
parse_acceptance_scenarios() {
    local spec_file="$1"
    local output_json=false

    # Check for --json flag
    if [[ "${2:-}" == "--json" ]]; then
        output_json=true
    fi

    if [[ ! -f "$spec_file" ]]; then
        echo "Error: Specification file not found: $spec_file" >&2
        return 1
    fi

    # Extract scenarios and parse Given-When-Then
    local scenarios=()
    local in_scenarios=false

    while IFS= read -r line; do
        if [[ "$line" =~ "### Acceptance Scenarios" ]] || [[ "$line" =~ "#### Acceptance Scenarios" ]]; then
            in_scenarios=true
            continue
        elif [[ "$line" =~ ^###.*$ ]] && $in_scenarios; then
            break
        elif $in_scenarios && [[ "$line" =~ [0-9]+\.\.*\*\*Given\*\*.*(.*)\*\*When\*\*.*(.*)\*\*Then\*\*.*(.*)$ ]]; then
            # Parse Given-When-Then from line
            local scenario_text="$line"
            local given="" when="" then=""

            if [[ "$scenario_text" =~ \*\*Given\*\*[[:space:]]*([^*]+)\*\*When\*\*[[:space:]]*([^*]+)\*\*Then\*\*[[:space:]]*(.+)$ ]]; then
                given="${BASH_REMATCH[1]}"
                when="${BASH_REMATCH[2]}"
                then="${BASH_REMATCH[3]}"

                # Clean up whitespace
                given=$(echo "$given" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
                when=$(echo "$when" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
                then=$(echo "$then" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')

                if $output_json; then
                    scenarios+=("{\"given\": \"$given\", \"when\": \"$when\", \"then\": \"$then\"}")
                else
                    scenarios+=("Given: $given | When: $when | Then: $then")
                fi
            fi
        fi
    done < "$spec_file"

    if [[ ${#scenarios[@]} -eq 0 ]]; then
        echo "Warning: No acceptance scenarios found in specification" >&2
        return 1
    fi

    if $output_json; then
        echo "[$(IFS=','; echo "${scenarios[*]}")]"
    else
        printf '%s\n' "${scenarios[@]}"
    fi
}

# Extract user scenarios for integration tests (backward compatibility)
extract_user_scenarios() {
    local spec_file="$1"

    # Extract scenarios between "### Acceptance Scenarios" and next "###"
    awk '/### Acceptance Scenarios/,/^###/ {
        if ($0 !~ /^###/) print
    }' "$spec_file" | grep -E "Given|When|Then" || {
        echo "Warning: No user scenarios found in specification" >&2
        return 1
    }
}

# Extract entities from data model (if available)
extract_entities() {
    local feature_dir="$1"
    local data_model="$feature_dir/data-model.md"

    if [[ -f "$data_model" ]]; then
        # Extract entity names from data model
        grep -E "^### [A-Z]" "$data_model" | sed 's/^### //' || true
    fi
}

# Generate contract tests from functional requirements
generate_contract_tests() {
    local spec_file="$1"
    local output_dir="$2"
    local test_dir="$output_dir/tests/contract"

    mkdir -p "$test_dir"

    local requirements
    requirements=$(extract_functional_requirements "$spec_file") || return 0

    # Generate contract test for each API-related requirement
    echo "$requirements" | while IFS= read -r requirement; do
        if [[ "$requirement" =~ (command|API|endpoint) ]]; then
            local test_name
            test_name=$(echo "$requirement" | sed -E 's/.*FR-([0-9]{3}).*/test_fr_\1_contract.py/')

            cat > "$test_dir/$test_name" << 'EOF'
#!/usr/bin/env python3
"""
Contract test generated from functional requirements.
This test MUST FAIL initially before implementation.
"""

import pytest
import json
from jsonschema import validate

class TestContractValidation:
    """Contract tests for API boundary validation"""

    def test_command_contract_validation(self):
        """
        GIVEN: A valid command request
        WHEN: Command is executed
        THEN: Response matches expected contract schema

        NOTE: This test MUST FAIL before implementation exists
        """
        # This will fail initially - implement to make it pass
        assert False, "Contract test not implemented - implement command first"

    def test_error_scenarios(self):
        """Test error conditions from functional requirements"""
        # Generate from edge cases in specification
        assert False, "Error scenario tests not implemented"
EOF
        fi
    done

    echo "Contract tests generated in $test_dir"
}

# Generate integration tests from user scenarios
generate_integration_tests() {
    local spec_file="$1"
    local output_dir="$2"
    local test_dir="$output_dir/tests/integration"

    mkdir -p "$test_dir"

    local scenarios
    scenarios=$(extract_user_scenarios "$spec_file") || return 0

    # Generate integration test file
    cat > "$test_dir/test_workflow_integration.py" << 'EOF'
#!/usr/bin/env python3
"""
Integration test generated from user scenarios.
Tests complete user workflows end-to-end.
"""

import pytest

class TestWorkflowIntegration:
    """Integration tests for complete user workflows"""

    def test_primary_user_workflow(self):
        """
        Test primary user story from specification

        GIVEN: Initial system state
        WHEN: User performs complete workflow
        THEN: Expected business outcome achieved

        NOTE: This test MUST FAIL before implementation exists
        """
        # This will fail initially - implement workflow to make it pass
        assert False, "Integration test not implemented - implement workflow first"

    def test_error_recovery_workflow(self):
        """Test error handling and recovery scenarios"""
        assert False, "Error recovery tests not implemented"
EOF

    echo "Integration tests generated in $test_dir"
}

# Generate unit tests for entities and business logic
generate_unit_tests() {
    local spec_file="$1"
    local output_dir="$2"
    local test_dir="$output_dir/tests/unit"

    mkdir -p "$test_dir"

    local feature_dir
    feature_dir=$(dirname "$spec_file")
    local entities
    entities=$(extract_entities "$feature_dir") || true

    if [[ -n "$entities" ]]; then
        echo "$entities" | while IFS= read -r entity; do
            local test_name
            test_name="test_$(echo "$entity" | tr '[:upper:]' '[:lower:]' | tr ' ' '_').py"

            cat > "$test_dir/$test_name" << EOF
#!/usr/bin/env python3
"""
Unit test for $entity generated from data model.
Tests individual component behavior and business rules.
"""

import pytest

class Test${entity// /}:
    """Unit tests for $entity"""

    def test_${entity,,}_creation_valid_data(self):
        """
        GIVEN: Valid $entity data
        WHEN: Creating new $entity instance
        THEN: Instance created with correct attributes

        NOTE: This test MUST FAIL before implementation exists
        """
        # This will fail initially - implement $entity to make it pass
        assert False, "$entity not implemented - implement model first"

    def test_${entity,,}_validation_rules(self):
        """Test business rules from functional requirements"""
        assert False, "Validation rules not implemented"
EOF
        done
    else
        # Generate generic unit test
        cat > "$test_dir/test_core_logic.py" << 'EOF'
#!/usr/bin/env python3
"""
Unit tests for core business logic.
"""

import pytest

class TestCoreLogic:
    """Unit tests for core functionality"""

    def test_core_functionality(self):
        """
        Test core business logic

        NOTE: This test MUST FAIL before implementation exists
        """
        assert False, "Core logic not implemented - implement functionality first"
EOF
    fi

    echo "Unit tests generated in $test_dir"
}

# Generate test summary and traceability
generate_test_summary() {
    local spec_file="$1"
    local output_dir="$2"
    local test_types=("$@")
    shift 2

    local summary_file="$output_dir/tests.md"
    local total_scenarios=0

    cat > "$summary_file" << EOF
# Generated Test Artifacts

**Feature**: $(basename "$(dirname "$spec_file")")
**Generated**: $(date '+%Y-%m-%d %H:%M:%S')
**Source**: $(basename "$spec_file")

## Test Coverage Summary

EOF

    # Count scenarios in each test type
    for test_type in "${test_types[@]}"; do
        local test_dir="$output_dir/tests/$test_type"
        if [[ -d "$test_dir" ]]; then
            local count
            count=$(find "$test_dir" -name "*.py" | wc -l | tr -d ' ')
            echo "- **${test_type^} Tests**: $count files" >> "$summary_file"
            total_scenarios=$((total_scenarios + count))
        fi
    done

    cat >> "$summary_file" << EOF

**Total Test Files**: $total_scenarios

## Test Execution Order

1. **Contract Tests**: Validate API boundaries and command interfaces
2. **Integration Tests**: Validate end-to-end user workflows
3. **Unit Tests**: Validate individual component behavior

## Test-First Requirements

⚠️ **CRITICAL**: All generated tests MUST FAIL before implementation begins.

This ensures proper Test-Driven Development:
1. **RED**: Tests fail (no implementation)
2. **GREEN**: Implement minimal code to pass tests
3. **REFACTOR**: Clean up while maintaining test coverage

## Generated Test Files

EOF

    # List all generated test files
    find "$output_dir/tests" -name "*.py" -type f | sort | while read -r test_file; do
        local rel_path
        rel_path=$(realpath --relative-to="$output_dir" "$test_file")
        echo "- \`$rel_path\`" >> "$summary_file"
    done

    echo "Test summary generated: $summary_file"
}

# Main test generation function
generate_tests() {
    local spec_file="$1"
    local output_dir="$2"

    echo "Generating test artifacts from: $(basename "$spec_file")"
    echo "Output directory: $output_dir"

    # Validate specification has required content
    if $VALIDATE_SPEC; then
        if ! extract_functional_requirements "$spec_file" >/dev/null 2>&1; then
            echo "Error: Specification too vague - no functional requirements found" >&2
            echo "Add FR-XXX requirements to generate meaningful tests" >&2
            exit 2
        fi
    fi

    # Generate each test type
    for test_type in "${TEST_TYPES[@]}"; do
        case "$test_type" in
            contract)
                generate_contract_tests "$spec_file" "$output_dir"
                ;;
            integration)
                generate_integration_tests "$spec_file" "$output_dir"
                ;;
            unit)
                generate_unit_tests "$spec_file" "$output_dir"
                ;;
            *)
                echo "Warning: Unknown test type: $test_type" >&2
                ;;
        esac
    done

    # Generate summary
    generate_test_summary "$spec_file" "$output_dir" "${TEST_TYPES[@]}"

    # Count test files by type
    local contract_tests integration_tests unit_tests total_tests
    contract_tests=$(find "$output_dir/tests/contract" -name "*.py" 2>/dev/null | wc -l | tr -d ' ')
    integration_tests=$(find "$output_dir/tests/integration" -name "*.py" 2>/dev/null | wc -l | tr -d ' ')
    unit_tests=$(find "$output_dir/tests/unit" -name "*.py" 2>/dev/null | wc -l | tr -d ' ')
    total_tests=$((contract_tests + integration_tests + unit_tests))

    # Output results
    if $JSON_MODE; then
        cat << EOF
{
    "tests_generated": true,
    "contract_tests": $contract_tests,
    "integration_tests": $integration_tests,
    "unit_tests": $unit_tests,
    "total_tests": $total_tests,
    "generated_artifacts": [
        {
            "artifact_type": "test_summary",
            "file_path": "$output_dir/tests.md",
            "scenario_count": $total_tests
        }
    ],
    "summary": {
        "total_scenarios": $total_tests,
        "test_types": $(printf '%s\n' "${TEST_TYPES[@]}" | jq -R . | jq -s .)
    }
}
EOF
    else
        echo "✅ Test generation completed successfully"
        echo "📁 Test files: $total_tests generated"
        echo "📋 Summary: $output_dir/tests.md"
        echo ""
        echo "⚠️  IMPORTANT: All tests must FAIL before implementation begins (TDD requirement)"
    fi
}

# Main execution
main() {
    parse_args "$@"
    generate_tests "$SPEC_FILE" "$OUTPUT_DIR"
}

# Execute main function with all arguments
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi