#!/usr/bin/env python3
"""
System Stats Display for LCD
Displays Raspberry Pi system statistics on LCD line 1 via REST API
"""

import requests
import time
import subprocess
import signal
import sys
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:5000/api"
UPDATE_INTERVAL = 5  # seconds between updates
LINE_NUM = 1  # Display on line 1 (second line)
SCROLL_SPEED = 0.3
SCROLL_LOOP = True

def get_cpu_temp():
    """Get CPU temperature in Celsius"""
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            temp = float(f.read().strip()) / 1000.0
            return f"{temp:.1f}°C"
    except:
        return "N/A"

def get_cpu_usage():
    """Get CPU usage percentage"""
    try:
        # Read /proc/stat for CPU usage
        with open('/proc/stat', 'r') as f:
            line = f.readline()
            values = [float(x) for x in line.split()[1:]]
            total = sum(values)
            idle = values[3]
            usage = 100 * (1 - idle / total) if total > 0 else 0
            return f"{usage:.1f}%"
    except:
        return "N/A"

def get_memory_usage():
    """Get memory usage percentage"""
    try:
        with open('/proc/meminfo', 'r') as f:
            lines = f.readlines()
            mem_total = 0
            mem_available = 0
            for line in lines:
                if 'MemTotal' in line:
                    mem_total = float(line.split()[1])
                elif 'MemAvailable' in line:
                    mem_available = float(line.split()[1])
            
            if mem_total > 0:
                mem_used = mem_total - mem_available
                mem_percent = (mem_used / mem_total) * 100
                return f"{mem_percent:.1f}%"
    except:
        pass
    return "N/A"

def get_disk_usage():
    """Get disk usage percentage for root partition"""
    try:
        result = subprocess.run(['df', '-h', '/'], capture_output=True, text=True)
        lines = result.stdout.strip().split('\n')
        if len(lines) > 1:
            parts = lines[1].split()
            if len(parts) >= 5:
                return parts[4]  # Usage percentage
    except:
        pass
    return "N/A"

def get_system_stats():
    """Collect all system statistics and format as string"""
    cpu_temp = get_cpu_temp()
    cpu_usage = get_cpu_usage()
    mem_usage = get_memory_usage()
    disk_usage = get_disk_usage()
    
    # Format stats string
    stats = f"CPU:{cpu_usage} Temp:{cpu_temp} RAM:{mem_usage} Disk:{disk_usage} | "
    return stats

def start_scrolling(text):
    """Start scrolling text on LCD line"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/display/line/{LINE_NUM}/scroll",
            json={
                "text": text,
                "speed": SCROLL_SPEED,
                "loop": SCROLL_LOOP
            },
            timeout=5
        )
        return response.status_code == 200
    except Exception as e:
        print(f"Error starting scroll: {e}")
        return False

def cleanup():
    """Clean up and clear the display on exit"""
    print("\nCleaning up...")
    try:
        # Stop scrolling on the line
        response = requests.post(
            f"{API_BASE_URL}/display/line/{LINE_NUM}/scroll/stop",
            timeout=5
        )
        if response.status_code == 200:
            print(f"Stopped scrolling on line {LINE_NUM}")
        
        # Clear the specific line by writing spaces
        response = requests.post(
            f"{API_BASE_URL}/display/line/{LINE_NUM}",
            json={"text": "", "align": "left"},
            timeout=5
        )
        if response.status_code == 200:
            print(f"Cleared line {LINE_NUM}")
    except Exception as e:
        print(f"Error during cleanup: {e}")

def signal_handler(signum, frame):
    """Handle signals (SIGTERM, SIGINT) for graceful shutdown"""
    print(f"\nReceived signal {signum}, shutting down...")
    cleanup()
    sys.exit(0)

def main():
    """Main loop to display system stats"""
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGTERM, signal_handler)  # systemctl stop
    signal.signal(signal.SIGINT, signal_handler)   # Ctrl+C
    
    print(f"System Stats Display started at {datetime.now()}")
    print(f"Displaying on line {LINE_NUM}, updating every {UPDATE_INTERVAL} seconds")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            # Get current stats
            stats_text = get_system_stats()
            
            # Display on LCD
            if start_scrolling(stats_text):
                print(f"[{datetime.now().strftime('%H:%M:%S')}] {stats_text}")
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Failed to update display")
            
            # Wait before next update
            time.sleep(UPDATE_INTERVAL)
            
    except KeyboardInterrupt:
        signal_handler(signal.SIGINT, None)
    except Exception as e:
        print(f"Error in main loop: {e}")
        cleanup()
        sys.exit(1)

if __name__ == "__main__":
    main()
