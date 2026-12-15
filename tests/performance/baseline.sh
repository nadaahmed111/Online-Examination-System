#!/usr/bin/env bash

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
RESULTS_DIR="$PROJECT_DIR/tests/results"

mkdir -p "$RESULTS_DIR"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
OUTPUT="$RESULTS_DIR/baseline_$TIMESTAMP.txt"

{
    echo "========================================"
    echo "ExamRush - System Baseline"
    echo "========================================"

    echo "Date:"
    date

    echo "Hostname:"
    hostname

    echo "Operating System:"
    cat /etc/os-release

    echo "CPU Count:"
    nproc

    echo "Memory Information:"
    free -h

    echo "Disk Information:"
    df -h /

    echo "CPU Baseline:"
    mpstat 1 5

    echo "System Resource Baseline:"
    vmstat 1 5

    echo "========================================"
    echo "Baseline collection completed."
    echo "========================================"

} | tee "$OUTPUT"

echo "Results saved to: $OUTPUT"
