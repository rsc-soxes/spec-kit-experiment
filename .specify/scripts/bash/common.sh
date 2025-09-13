#!/usr/bin/env bash
# Common Utility Functions
# JSON parsing and general utilities for Specify framework
set -euo pipefail

# Color codes for output formatting
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly PURPLE='\033[0;35m'
readonly CYAN='\033[0;36m'
readonly NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}ℹ️  $*${NC}" >&2
}

log_success() {
    echo -e "${GREEN}✅ $*${NC}" >&2
}

log_warning() {
    echo -e "${YELLOW}⚠️  $*${NC}" >&2
}

log_error() {
    echo -e "${RED}❌ $*${NC}" >&2
}

log_debug() {
    if [[ "${DEBUG:-false}" == "true" ]]; then
        echo -e "${PURPLE}🐛 $*${NC}" >&2
    fi
}

# Check if required commands are available
check_dependencies() {
    local missing_deps=()

    # Check for jq (JSON processing)
    if ! command -v jq >/dev/null 2>&1; then
        missing_deps+=("jq")
    fi

    # Check for git
    if ! command -v git >/dev/null 2>&1; then
        missing_deps+=("git")
    fi

    if [[ ${#missing_deps[@]} -gt 0 ]]; then
        log_error "Missing required dependencies: ${missing_deps[*]}"
        log_info "Install missing dependencies:"
        for dep in "${missing_deps[@]}"; do
            case "$dep" in
                jq)
                    log_info "  macOS: brew install jq"
                    log_info "  Ubuntu: apt install jq"
                    ;;
                git)
                    log_info "  macOS: xcode-select --install"
                    log_info "  Ubuntu: apt install git"
                    ;;
            esac
        done
        return 1
    fi

    return 0
}

# JSON parsing utilities using jq
parse_json() {
    local json_file="$1"
    local query="$2"
    local default_value="${3:-null}"

    # Validate inputs
    if [[ -z "$json_file" || -z "$query" ]]; then
        log_error "Usage: parse_json <json_file> <jq_query> [default_value]"
        return 1
    fi

    # Check if file exists
    if [[ ! -f "$json_file" ]]; then
        log_error "JSON file not found: $json_file"
        return 1
    fi

    # Validate JSON format first
    if ! jq empty "$json_file" 2>/dev/null; then
        log_error "Invalid JSON in file: $json_file"
        return 1
    fi

    # Parse with error handling and default value
    local result
    result=$(jq -r "$query // \"$default_value\"" "$json_file" 2>/dev/null) || {
        log_error "Failed to parse JSON query: $query"
        log_debug "File: $json_file"
        return 1
    }

    echo "$result"
}

# Create JSON output
create_json() {
    local -A data=()

    # Parse key=value pairs from arguments
    while [[ $# -gt 0 ]]; do
        if [[ "$1" =~ ^([^=]+)=(.*)$ ]]; then
            data["${BASH_REMATCH[1]}"]="${BASH_REMATCH[2]}"
        else
            log_error "Invalid key=value pair: $1"
            return 1
        fi
        shift
    done

    # Build JSON object
    local json="{"
    local first=true

    for key in "${!data[@]}"; do
        if [[ "$first" == "true" ]]; then
            first=false
        else
            json+=","
        fi

        # Escape value for JSON
        local escaped_value
        escaped_value=$(printf '%s' "${data[$key]}" | jq -R .)
        json+="\"$key\":$escaped_value"
    done

    json+="}"
    echo "$json"
}

# Validate JSON against simple schema
validate_json_schema() {
    local json_file="$1"
    local required_fields=("${@:2}")

    if [[ ! -f "$json_file" ]]; then
        log_error "JSON file not found: $json_file"
        return 1
    fi

    # Check each required field
    for field in "${required_fields[@]}"; do
        local value
        value=$(parse_json "$json_file" ".$field" "null")

        if [[ "$value" == "null" || -z "$value" ]]; then
            log_error "Missing required field: $field"
            return 1
        fi
    done

    log_debug "JSON schema validation passed for: $json_file"
    return 0
}

# File utilities
ensure_directory() {
    local dir_path="$1"
    local description="${2:-directory}"

    if [[ ! -d "$dir_path" ]]; then
        log_info "Creating $description: $dir_path"
        mkdir -p "$dir_path" || {
            log_error "Failed to create $description: $dir_path"
            return 1
        }
    fi

    return 0
}

backup_file() {
    local file_path="$1"
    local backup_suffix="${2:-.backup.$(date +%Y%m%d_%H%M%S)}"

    if [[ -f "$file_path" ]]; then
        local backup_path="${file_path}${backup_suffix}"
        cp "$file_path" "$backup_path" || {
            log_error "Failed to backup file: $file_path"
            return 1
        }
        log_debug "Backed up: $file_path -> $backup_path"
    fi

    return 0
}

# Git utilities
get_current_branch() {
    git branch --show-current 2>/dev/null || {
        log_error "Not in a git repository or no current branch"
        return 1
    }
}

get_repo_root() {
    git rev-parse --show-toplevel 2>/dev/null || {
        log_error "Not in a git repository"
        return 1
    }
}

is_feature_branch() {
    local branch_name="${1:-$(get_current_branch)}"

    if [[ "$branch_name" =~ ^[0-9]{3}- ]]; then
        return 0
    else
        return 1
    fi
}

# Path utilities
get_absolute_path() {
    local path="$1"

    if [[ "$path" = /* ]]; then
        # Already absolute
        echo "$path"
    else
        # Convert relative to absolute
        echo "$(cd "$(dirname "$path")" && pwd)/$(basename "$path")"
    fi
}

get_relative_path() {
    local target_path="$1"
    local base_path="${2:-$PWD}"

    # Use realpath if available, fallback to python
    if command -v realpath >/dev/null 2>&1; then
        realpath --relative-to="$base_path" "$target_path" 2>/dev/null || echo "$target_path"
    else
        python3 -c "import os; print(os.path.relpath('$target_path', '$base_path'))" 2>/dev/null || echo "$target_path"
    fi
}

# String utilities
trim_whitespace() {
    local string="$1"
    # Remove leading and trailing whitespace
    echo "$string" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
}

slugify() {
    local text="$1"
    # Convert to lowercase, replace spaces/special chars with hyphens
    echo "$text" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/-\+/-/g' | sed 's/^-//' | sed 's/-$//'
}

# Array utilities
array_contains() {
    local element="$1"
    shift
    local array=("$@")

    for item in "${array[@]}"; do
        if [[ "$item" == "$element" ]]; then
            return 0
        fi
    done

    return 1
}

join_array() {
    local delimiter="$1"
    shift
    local array=("$@")

    local result=""
    local first=true

    for item in "${array[@]}"; do
        if [[ "$first" == "true" ]]; then
            first=false
            result="$item"
        else
            result+="$delimiter$item"
        fi
    done

    echo "$result"
}

# Template variable substitution
substitute_variables() {
    local template_content="$1"
    shift
    local -A variables=()

    # Parse variable assignments
    while [[ $# -gt 0 ]]; do
        if [[ "$1" =~ ^([^=]+)=(.*)$ ]]; then
            variables["${BASH_REMATCH[1]}"]="${BASH_REMATCH[2]}"
        fi
        shift
    done

    # Perform substitutions
    local result="$template_content"
    for var in "${!variables[@]}"; do
        # Replace %VAR% patterns
        result="${result//\%${var}\%/${variables[$var]}}"
        # Replace ${VAR} patterns
        result="${result//\$\{${var}\}/${variables[$var]}}"
    done

    echo "$result"
}

# Date utilities
timestamp() {
    date '+%Y-%m-%d %H:%M:%S'
}

iso_date() {
    date '+%Y-%m-%d'
}

# Error handling utilities
handle_error() {
    local exit_code=$?
    local line_number=$1
    local command="$2"

    log_error "Command failed with exit code $exit_code on line $line_number: $command"
    exit $exit_code
}

# Set up error handling trap (optional, call this in scripts that want it)
setup_error_handling() {
    trap 'handle_error $LINENO "$BASH_COMMAND"' ERR
}

# Performance utilities
time_command() {
    local description="$1"
    shift

    log_info "Starting: $description"
    local start_time=$(date +%s.%N)

    "$@"
    local exit_code=$?

    local end_time=$(date +%s.%N)
    local duration=$(echo "$end_time - $start_time" | bc 2>/dev/null || echo "unknown")

    if [[ $exit_code -eq 0 ]]; then
        log_success "Completed: $description (${duration}s)"
    else
        log_error "Failed: $description (${duration}s)"
    fi

    return $exit_code
}

# Initialization
initialize_common() {
    # Check dependencies when sourced
    check_dependencies || {
        log_error "Common utilities initialization failed"
        return 1
    }

    # Set LC_ALL for consistent text processing performance
    export LC_ALL=C

    log_debug "Common utilities initialized"
}

# Auto-initialize when sourced (but not when executed directly)
if [[ "${BASH_SOURCE[0]}" != "${0}" ]]; then
    initialize_common
fi

# Export functions for use in other scripts
export -f log_info log_success log_warning log_error log_debug
export -f parse_json create_json validate_json_schema
export -f ensure_directory backup_file
export -f get_current_branch get_repo_root is_feature_branch
export -f get_absolute_path get_relative_path
export -f trim_whitespace slugify
export -f array_contains join_array
export -f substitute_variables
export -f timestamp iso_date
export -f time_command