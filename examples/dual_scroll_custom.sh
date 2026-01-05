#!/bin/bash
# Dual Line Scrolling - Custom Text

if [ $# -eq 0 ]; then
    echo "Usage: $0 <duration_seconds>"
    echo "Example: $0 30"
    echo
    echo "This will scroll two different messages on each line."
    echo "Edit ~/lcd-api/dual_scroll.py to change the messages."
    exit 1
fi

DURATION=$1

echo "Starting dual line scrolling for $DURATION seconds..."
python3 ~/lcd-api/dual_scroll.py &
PID=$!

sleep $DURATION

kill $PID 2>/dev/null
curl -s -X POST http://localhost:5000/api/display/clear >/dev/null
echo "Stopped and cleared display."
