# LCD API Examples

This directory contains example scripts demonstrating LCD API usage.

## System Stats Display

**File:** 

Displays real-time Raspberry Pi system statistics on the LCD with auto-scrolling.

```bash
python3 ../system_stats_display.py
```

Can be installed as a systemd service using .

## Dual Line Scrolling

**Files:** 
-  - Python script for independent dual-line scrolling
-  - Shell wrapper for timed execution

Demonstrates scrolling different messages on each LCD line simultaneously.

```bash
python3 dual_scroll.py
# Or with timer
./dual_scroll_custom.sh
```

## Test Script

**File:** 

Automated test script for basic API endpoints.

```bash
./test_api.sh
```
