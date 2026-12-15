#!/usr/bin/env bash

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
RESULTS_DIR="$PROJECT_DIR/tests/results"

mkdir -p "$RESULTS_DIR"

DEPLOYMENT="${1:-local}"
DURATION="${2:-40}"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)

CPU_OUTPUT="$RESULTS_DIR/${DEPLOYMENT}_${TIMESTAMP}_cpu.txt"
RAM_OUTPUT="$RESULTS_DIR/${DEPLOYMENT}_${TIMESTAMP}_ram.txt"

echo "========================================"
echo "ExamRush - Resource Monitoring"
echo "========================================"

echo "Deployment: $DEPLOYMENT"
echo "Duration: $DURATION seconds"
echo "Date: $(date)"

echo "Monitoring CPU and RAM..."

LC_ALL=C mpstat 1 "$DURATION" > "$CPU_OUTPUT" &
CPU_PID=$!

LC_ALL=C sar -r 1 "$DURATION" > "$RAM_OUTPUT" &
RAM_PID=$!

wait "$CPU_PID"
wait "$RAM_PID"

echo "========================================"
echo "Resource monitoring completed."
echo "========================================"

echo "CPU results: $CPU_OUTPUT"
echo "RAM results: $RAM_OUTPUT"
