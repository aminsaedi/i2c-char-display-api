#!/bin/bash
# LCD API Test Script

API="http://localhost:5000"

echo "=== Testing LCD 1602 REST API ==="
echo

echo "1. Health Check:"
curl -s $API/api/system/health | python3 -m json.tool
echo

echo "2. System Info:"
curl -s $API/api/system/info | python3 -m json.tool
echo

echo "3. Clear Display:"
curl -s -X POST $API/api/display/clear | python3 -m json.tool
sleep 1

echo "4. Display 'Hello World':"
curl -s -X POST $API/api/display/text \
  -H 'Content-Type: application/json' \
  -d '{"text":"Hello World","row":0,"col":0}' | python3 -m json.tool
sleep 2

echo "5. Turn Backlight Off:"
curl -s -X PUT $API/api/backlight \
  -H 'Content-Type: application/json' \
  -d '{"enabled":false}' | python3 -m json.tool
sleep 2

echo "6. Turn Backlight On:"
curl -s -X PUT $API/api/backlight \
  -H 'Content-Type: application/json' \
  -d '{"enabled":true}' | python3 -m json.tool
sleep 1

echo "7. Display State:"
curl -s $API/api/display/state | python3 -m json.tool
echo

echo "8. List Custom Character Presets:"
curl -s $API/api/custom-chars/presets | python3 -m json.tool | head -30
echo

echo "=== All basic tests complete ==="
