#!/usr/bin/env bash
# Markdown Template Processing Utility
# Process markdown templates with variable substitution and formatting preservation
set -euo pipefail

# Script directory for sourcing utilities
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source common utilities
if [[ -f "$SCRIPT_DIR/common.sh" ]]; then
    source "$SCRIPT_DIR/common.sh"
fi

show_help() {
    cat << EOF
Usage: $(basename "$0") [OPTIONS] TEMPLATE_FILE OUTPUT_FILE

Process markdown templates with variable substitution while preserving formatting.

ARGUMENTS:
    TEMPLATE_FILE    Input template file (supports .md, .j2, .template extensions)
    OUTPUT_FILE      Output file path

OPTIONS:
    --variables      File containing variable definitions (key=value format)
    --set VAR=VALUE  Set individual variables (can be used multiple times)
    --validate       Validate template before processing
    --preserve-code  Preserve code blocks during processing (default: true)
    --format         Output format: markdown, html (default: markdown)
    --help, -h       Show this help message

VARIABLE FORMATS SUPPORTED:
    %VARIABLE%       Percent-delimited variables
    \${VARIABLE}      Bash-style variables
    {{VARIABLE}}     Template-style variables

EXAMPLES:
    $(basename "$0") template.md output.md --set TITLE="My Document"
    $(basename "$0") --variables vars.txt template.j2 result.md
    $(basename "$0") --validate --preserve-code spec.template spec.md

EXIT CODES:
    0    Template processed successfully
    1    Invalid arguments or missing files
    2    Template validation failed
    3    Processing failed due to template errors
EOF
}

# Parse command line arguments
parse_args() {
    TEMPLATE_FILE=""
    OUTPUT_FILE=""
    VARIABLES_FILE=""
    VALIDATE_TEMPLATE=false
    PRESERVE_CODE=true
    OUTPUT_FORMAT="markdown"
    TEMPLATE_VARS=()
    TEMPLATE_VAR_NAMES=()

    while [[ $# -gt 0 ]]; do
        case $1 in
            --variables)
                VARIABLES_FILE="$2"
                shift 2
                ;;
            --set)
                if [[ "$2" =~ ^([^=]+)=(.*)$ ]]; then
                    TEMPLATE_VAR_NAMES+=("${BASH_REMATCH[1]}")
                    TEMPLATE_VARS+=("${BASH_REMATCH[2]}")
                else
                    echo "Error: Invalid variable format: $2 (use VAR=VALUE)" >&2
                    exit 1
                fi
                shift 2
                ;;
            --validate)
                VALIDATE_TEMPLATE=true
                shift
                ;;
            --preserve-code)
                PRESERVE_CODE=true
                shift
                ;;
            --no-preserve-code)
                PRESERVE_CODE=false
                shift
                ;;
            --format)
                OUTPUT_FORMAT="$2"
                shift 2
                ;;
            --help|-h)
                show_help
                exit 0
                ;;
            -*)
                echo "Error: Unknown option: $1" >&2
                show_help
                exit 1
                ;;
            *)
                if [[ -z "$TEMPLATE_FILE" ]]; then
                    TEMPLATE_FILE="$1"
                elif [[ -z "$OUTPUT_FILE" ]]; then
                    OUTPUT_FILE="$1"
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
    if [[ -z "$TEMPLATE_FILE" || -z "$OUTPUT_FILE" ]]; then
        echo "Error: TEMPLATE_FILE and OUTPUT_FILE are required" >&2
        show_help
        exit 1
    fi

    # Validate template file exists
    if [[ ! -f "$TEMPLATE_FILE" ]]; then
        echo "Error: Template file not found: $TEMPLATE_FILE" >&2
        exit 1
    fi
}

# Load variables from file
load_variables_file() {
    local vars_file="$1"

    if [[ ! -f "$vars_file" ]]; then
        echo "Error: Variables file not found: $vars_file" >&2
        return 1
    fi

    echo "Loading variables from: $vars_file" >&2

    # Read variables in key=value format
    while IFS='=' read -r key value; do
        # Skip empty lines and comments
        [[ -z "$key" || "$key" =~ ^[[:space:]]*# ]] && continue

        # Remove quotes from value if present
        value=$(echo "$value" | sed 's/^["'"'"']\(.*\)["'"'"']$/\1/')

        TEMPLATE_VAR_NAMES+=("$key")
        TEMPLATE_VARS+=("$value")
    done < "$vars_file"
}

# Extract template variables from a template file
extract_template_variables() {
    local template_file="$1"

    if [[ ! -f "$template_file" ]]; then
        echo "Error: Template file not found: $template_file" >&2
        return 1
    fi

    # Extract variables using different patterns
    local variables=()

    # Extract {{VAR}} patterns
    while IFS= read -r line; do
        while [[ $line =~ \{\{([A-Za-z_][A-Za-z0-9_]*)\}\} ]]; do
            variables+=("${BASH_REMATCH[1]}")
            line=${line/${BASH_REMATCH[0]}/}
        done
    done < "$template_file"

    # Extract %VAR% patterns
    while IFS= read -r line; do
        while [[ $line =~ %([A-Za-z_][A-Za-z0-9_]*)% ]]; do
            variables+=("${BASH_REMATCH[1]}")
            line=${line/${BASH_REMATCH[0]}/}
        done
    done < "$template_file"

    # Extract ${VAR} patterns
    while IFS= read -r line; do
        while [[ $line =~ \$\{([A-Za-z_][A-Za-z0-9_]*)\} ]]; do
            variables+=("${BASH_REMATCH[1]}")
            line=${line/${BASH_REMATCH[0]}/}
        done
    done < "$template_file"

    # Remove duplicates and sort
    if [[ ${#variables[@]} -gt 0 ]]; then
        printf '%s\n' "${variables[@]}" | sort -u
    fi
}

# Validate template structure and syntax
validate_template() {
    local template_file="$1"

    echo "Validating template: $(basename "$template_file")" >&2

    local errors=0

    # Check for unclosed code blocks
    local code_blocks
    code_blocks=$(grep -c '^```' "$template_file" || echo "0")
    if ((code_blocks % 2 != 0)); then
        echo "Error: Unclosed code block detected in template" >&2
        ((errors++))
    fi

    # Check for unclosed variable patterns
    if grep -q '{{[^}]*$' "$template_file" || grep -q '^[^{]*}}' "$template_file"; then
        echo "Error: Unclosed {{}} variable pattern detected" >&2
        ((errors++))
    fi

    if [[ $errors -gt 0 ]]; then
        echo "Error: Template validation failed with $errors issues" >&2
        return 2
    fi

    echo "Template validation passed" >&2
    return 0
}

# Perform variable substitution
substitute_template_variables() {
    local content="$1"
    local result="$content"

    echo "Performing variable substitution" >&2

    for i in "${!TEMPLATE_VAR_NAMES[@]}"; do
        local var_name="${TEMPLATE_VAR_NAMES[$i]}"
        local var_value="${TEMPLATE_VARS[$i]}"

        # Escape special characters for sed
        local escaped_value
        escaped_value=$(printf '%s\n' "$var_value" | sed 's/[[\.*^$()+?{|]/\\&/g')

        # Replace different variable formats
        result=$(echo "$result" | sed "s/%${var_name}%/${escaped_value}/g")
        result=$(echo "$result" | sed "s/\${${var_name}}/${escaped_value}/g")
        result=$(echo "$result" | sed "s/{{${var_name}}}/${escaped_value}/g")
    done

    echo "$result"
}

# Add standard template variables
add_standard_variables() {
    # Add standard variables
    TEMPLATE_VAR_NAMES+=("DATE" "TIMESTAMP" "YEAR")
    TEMPLATE_VARS+=("$(date '+%Y-%m-%d')" "$(date '+%Y-%m-%d %H:%M:%S')" "$(date +%Y)")

    # Add git-related variables if in a git repo
    if git rev-parse --git-dir >/dev/null 2>&1; then
        TEMPLATE_VAR_NAMES+=("BRANCH" "COMMIT")
        TEMPLATE_VARS+=("$(git branch --show-current 2>/dev/null || echo 'unknown')" "$(git rev-parse --short HEAD 2>/dev/null || echo 'unknown')")
    fi
}

# Post-process markdown formatting
post_process_markdown() {
    local content="$1"
    local result="$content"

    # Remove trailing whitespace
    result=$(echo "$result" | sed 's/[[:space:]]*$//')

    echo "$result"
}

# Main template processing function
process_template() {
    local template_file="$1"
    local output_file="$2"

    echo "Processing template: $(basename "$template_file")" >&2

    # Read template content
    local template_content
    template_content=$(<"$template_file")

    # Validate template if requested
    if $VALIDATE_TEMPLATE; then
        validate_template "$template_file" || return $?
    fi

    # Add standard variables
    add_standard_variables

    # Perform variable substitution
    local processed_content
    processed_content=$(substitute_template_variables "$template_content")

    # Post-process markdown formatting
    if [[ "$OUTPUT_FORMAT" == "markdown" ]]; then
        processed_content=$(post_process_markdown "$processed_content")
    fi

    # Ensure output directory exists
    local output_dir
    output_dir=$(dirname "$output_file")
    mkdir -p "$output_dir"

    # Write processed content to output file
    echo "$processed_content" > "$output_file"

    echo "Template processed: $(basename "$output_file")" >&2
    echo "Variables substituted: ${#TEMPLATE_VAR_NAMES[@]}" >&2
    echo "Output format: $OUTPUT_FORMAT" >&2
}

# Main execution function
main() {
    parse_args "$@"

    # Load variables from file if specified
    if [[ -n "$VARIABLES_FILE" ]]; then
        load_variables_file "$VARIABLES_FILE"
    fi

    # Process the template
    process_template "$TEMPLATE_FILE" "$OUTPUT_FILE"
}

# Execute main function with all arguments
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi