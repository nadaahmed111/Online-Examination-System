#!/usr/bin/env bash

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
RESULTS_DIR="$PROJECT_DIR/tests/results"

mkdir -p "$RESULTS_DIR"

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 URL DEPLOYMENT_NAME"
    exit 1
fi

URL="$1"
DEPLOYMENT="$2"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)

REQUESTS=1000

echo "========================================"
echo "ExamRush - Load Testing"
echo "========================================"

echo "Deployment: $DEPLOYMENT"
echo "Target URL: $URL"
echo "Date: $(date)"

for CONCURRENCY in 1 10 50 100; do

    OUTPUT="$RESULTS_DIR/${DEPLOYMENT}_${TIMESTAMP}_c${CONCURRENCY}.txt"

    echo "Testing concurrency: $CONCURRENCY"

    ab -n "$REQUESTS" -c "$CONCURRENCY" -s 30 "$URL" 2>&1 | tee "$OUTPUT"

    echo "Results saved to: $OUTPUT"

    sleep 5

done

echo "========================================"
echo "Load testing completed."
echo "========================================"
