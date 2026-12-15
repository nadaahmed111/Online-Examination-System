#!/usr/bin/env bash

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
RESULTS_DIR="$PROJECT_DIR/tests/results"

mkdir -p "$RESULTS_DIR"

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 URL DEPLOYMENT_NAME DURATION"
    exit 1
fi

URL="$1"
DEPLOYMENT="$2"
DURATION="$3"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)

OUTPUT="$RESULTS_DIR/${DEPLOYMENT}_${TIMESTAMP}_recovery.csv"

echo "========================================"
echo "ExamRush - Recovery Monitoring"
echo "========================================"

echo "Target: $URL"
echo "Deployment: $DEPLOYMENT"
echo "Duration: $DURATION seconds"

echo "timestamp,http_status,response_time,status" > "$OUTPUT"

START=$SECONDS

while [ "$((SECONDS - START))" -lt "$DURATION" ]; do

    NOW=$(date '+%Y-%m-%dT%H:%M:%S.%3N%z')

    if RESULT=$(curl -s -o /dev/null \
        --connect-timeout 1 \
        --max-time 2 \
        -w "%{http_code},%{time_total}" "$URL"); then

        HTTP_CODE="${RESULT%%,*}"

        if [ "$HTTP_CODE" = "200" ]; then
            STATUS="UP"
        else
            STATUS="DOWN"
        fi

    else
        STATUS="DOWN"
    fi

    echo "$NOW,$RESULT,$STATUS" | tee -a "$OUTPUT"

    sleep 1

done

echo "========================================"
echo "Recovery monitoring completed."
echo "========================================"

echo "Results saved to: $OUTPUT"
