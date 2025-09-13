#!/usr/bin/env bash
# Enhanced Plan Setup Script
# Integrates test artifacts into implementation planning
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
            echo "Enhanced plan setup with test integration"
            exit 0
            ;;
    esac
done

# Get current feature directory
FEATURE_DIR="${PWD}"
if [[ ! -f "$FEATURE_DIR/spec.md" ]]; then
    echo "Error: No spec.md found in current directory. Run from feature directory." >&2
    exit 1
fi

# Check workflow prerequisites - tests phase must be complete (or legacy spec)
SPEC_FILE="$FEATURE_DIR/spec.md"
WORKFLOW_TYPE="test-driven"

# Determine if this is a legacy specification
if ! grep -q "## Requirements.*(mandatory)" "$SPEC_FILE" 2>/dev/null; then
    WORKFLOW_TYPE="legacy"
fi

# For test-driven workflow, require tests phase completion
if [[ "$WORKFLOW_TYPE" == "test-driven" ]]; then
    TESTS_DIR="$FEATURE_DIR/tests"
    if [[ ! -d "$TESTS_DIR" ]] || [[ ! -d "$TESTS_DIR/contract" ]] || [[ ! -d "$TESTS_DIR/integration" ]] || [[ ! -d "$TESTS_DIR/unit" ]]; then
        echo "Error: Tests phase not complete. Run /tests command first." >&2
        echo "Missing test artifacts required for enhanced planning." >&2
        if $JSON_MODE; then
            echo '{"error": "tests_required", "message": "Run /tests command first"}' >&2
        fi
        exit 2
    fi
fi

# Create plan file paths
PLAN_FILE="$FEATURE_DIR/plan.md"
RESEARCH_FILE="$FEATURE_DIR/research.md"
DATA_MODEL_FILE="$FEATURE_DIR/data-model.md"
CONTRACTS_DIR="$FEATURE_DIR/contracts"

# Generate implementation plan with test integration
generate_implementation_plan() {
    local feature_dir="$1"
    local workflow_type="$2"

    # Get feature name
    local feature_name
    feature_name=$(basename "$feature_dir")

    # Create plan with test integration
    cat > "$PLAN_FILE" << EOF
# Implementation Plan: $(grep -m1 "^# " "$SPEC_FILE" | sed 's/^# //' || echo "$feature_name")

## Technical Context

**Language/Version**: TBD (determined from specification analysis)
**Testing Framework**: pytest (Python), jest (JavaScript), etc.
**Architecture Pattern**: TBD

## Test-Driven Implementation Strategy

EOF

    if [[ "$workflow_type" == "test-driven" ]]; then
        cat >> "$PLAN_FILE" << EOF
### Test Coverage Overview

This implementation follows the generated test artifacts:

- **Contract Tests**: Validate API boundaries and command interfaces
- **Integration Tests**: Validate end-to-end user workflows
- **Unit Tests**: Validate individual component behavior

### Test Integration Points

EOF

        # List test files if they exist
        if [[ -d "$feature_dir/tests" ]]; then
            echo "#### Generated Test Files" >> "$PLAN_FILE"
            echo "" >> "$PLAN_FILE"
            find "$feature_dir/tests" -name "*.py" -type f | sort | while read -r test_file; do
                local rel_path
                rel_path=$(realpath --relative-to="$feature_dir" "$test_file")
                echo "- \`$rel_path\`" >> "$PLAN_FILE"
            done
            echo "" >> "$PLAN_FILE"
        fi

        cat >> "$PLAN_FILE" << EOF
### Implementation Phases

1. **Setup Phase**: Environment and dependencies
2. **Red Phase**: Confirm all tests fail
3. **Green Phase**: Implement minimal code to pass tests
4. **Refactor Phase**: Clean up while maintaining test coverage

EOF
    else
        cat >> "$PLAN_FILE" << EOF
### Legacy Implementation Approach

This feature follows a traditional specification-driven approach:

1. **Analysis Phase**: Break down requirements
2. **Design Phase**: Architecture and component design
3. **Implementation Phase**: Code implementation
4. **Testing Phase**: Add tests after implementation

EOF
    fi

    cat >> "$PLAN_FILE" << EOF
## Architecture Design

### Core Components

TBD - Will be determined from functional requirements analysis

### Data Flow

TBD - Will be determined from user scenarios

### Error Handling Strategy

TBD - Will be determined from edge cases in specification

## Implementation Checklist

- [ ] Environment setup and dependencies
- [ ] Core component structure
- [ ] Business logic implementation
- [ ] Error handling and validation
- [ ] Integration points
- [ ] Performance optimization
- [ ] Documentation updates

## Notes

Generated on: $(date '+%Y-%m-%d %H:%M:%S')
Workflow type: $workflow_type
Source specification: $(basename "$SPEC_FILE")
EOF

    echo "Implementation plan generated: $PLAN_FILE"
}

# Generate supporting research file
generate_research_file() {
    local feature_dir="$1"

    cat > "$RESEARCH_FILE" << EOF
# Research & Analysis

## Specification Analysis

Source: $(basename "$SPEC_FILE")

### Functional Requirements Breakdown

EOF

    # Extract and analyze functional requirements
    if grep -q "FR-" "$SPEC_FILE"; then
        echo "#### Identified Requirements" >> "$RESEARCH_FILE"
        echo "" >> "$RESEARCH_FILE"
        grep -E "FR-[0-9]{3}" "$SPEC_FILE" | while read -r req; do
            echo "- $req" >> "$RESEARCH_FILE"
        done
        echo "" >> "$RESEARCH_FILE"
    fi

    cat >> "$RESEARCH_FILE" << EOF
### User Scenarios Analysis

EOF

    # Extract user scenarios
    if grep -q "Acceptance Scenarios" "$SPEC_FILE"; then
        echo "#### Key Workflows" >> "$RESEARCH_FILE"
        echo "" >> "$RESEARCH_FILE"
        awk '/### Acceptance Scenarios/,/^###/ {
            if ($0 !~ /^###/) print "- " $0
        }' "$SPEC_FILE" >> "$RESEARCH_FILE"
        echo "" >> "$RESEARCH_FILE"
    fi

    cat >> "$RESEARCH_FILE" << EOF
## Technical Research

### Technology Stack Considerations

TBD - Research optimal technology choices

### Performance Requirements

TBD - Analyze performance implications

### Security Considerations

TBD - Identify security requirements

## Implementation Risks

- Risk 1: TBD
- Risk 2: TBD

## Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| $(date '+%Y-%m-%d') | Initial research | Started implementation planning |

EOF

    echo "Research file generated: $RESEARCH_FILE"
}

# Generate data model file
generate_data_model() {
    local feature_dir="$1"

    cat > "$DATA_MODEL_FILE" << EOF
# Data Model

## Core Entities

EOF

    # Try to extract entities from specification
    if grep -q -E "(entity|model|data)" "$SPEC_FILE"; then
        echo "### Identified from Specification" >> "$DATA_MODEL_FILE"
        echo "" >> "$DATA_MODEL_FILE"
        echo "TBD - Extract entities from functional requirements" >> "$DATA_MODEL_FILE"
        echo "" >> "$DATA_MODEL_FILE"
    fi

    cat >> "$DATA_MODEL_FILE" << EOF
## Relationships

TBD - Define entity relationships

## Data Flow

### Input Data
- TBD

### Output Data
- TBD

### Processing Rules
- TBD

## Persistence Strategy

TBD - Determine data storage requirements

EOF

    echo "Data model file generated: $DATA_MODEL_FILE"
}

# Create contracts directory structure
create_contracts_structure() {
    local feature_dir="$1"

    mkdir -p "$CONTRACTS_DIR"

    # Create placeholder API contract
    cat > "$CONTRACTS_DIR/api-contract.json" << EOF
{
  "openapi": "3.0.0",
  "info": {
    "title": "$(grep -m1 "^# " "$SPEC_FILE" | sed 's/^# //' || echo "Feature API")",
    "version": "1.0.0",
    "description": "Generated API contract"
  },
  "paths": {
    "/placeholder": {
      "get": {
        "summary": "Placeholder endpoint",
        "responses": {
          "200": {
            "description": "Success response"
          }
        }
      }
    }
  }
}
EOF

    echo "Contracts directory created: $CONTRACTS_DIR"
}

# Main execution
main() {
    # Check workflow state
    if ! validate_workflow_state "$FEATURE_DIR" --json >/dev/null 2>&1; then
        echo "Warning: Workflow validation issues detected" >&2
    fi

    # Generate all planning artifacts
    generate_implementation_plan "$FEATURE_DIR" "$WORKFLOW_TYPE"
    generate_research_file "$FEATURE_DIR"
    generate_data_model "$FEATURE_DIR"
    create_contracts_structure "$FEATURE_DIR"

    # Output results
    if $JSON_MODE; then
        cat << EOF
{
    "success": true,
    "workflow_type": "$WORKFLOW_TYPE",
    "generated_files": [
        "$PLAN_FILE",
        "$RESEARCH_FILE",
        "$DATA_MODEL_FILE",
        "$CONTRACTS_DIR/api-contract.json"
    ],
    "feature_dir": "$FEATURE_DIR",
    "tests_integrated": $([ "$WORKFLOW_TYPE" == "test-driven" ] && echo true || echo false)
}
EOF
    else
        echo "✅ Enhanced plan generation completed"
        echo "📋 Implementation plan: $(basename "$PLAN_FILE")"
        echo "🔬 Research file: $(basename "$RESEARCH_FILE")"
        echo "📊 Data model: $(basename "$DATA_MODEL_FILE")"
        echo "📜 Contracts: $(basename "$CONTRACTS_DIR")"
        echo ""
        echo "Workflow type: $WORKFLOW_TYPE"
        if [[ "$WORKFLOW_TYPE" == "test-driven" ]]; then
            echo "⚠️  Tests are integrated into implementation plan"
        fi
    fi
}

# Execute main function
main
