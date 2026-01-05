#!/usr/bin/env python3
import requests
import time

API_BASE = 'http://localhost:5000/api'

# Two different texts to scroll
line1_text = 'First line: This is a long scrolling message for line 1 of the LCD display!'
line2_text = 'Second line: Different text scrolling on line 2 with unique content here!'

# Add padding for smooth scrolling
line1_text += '    '
line2_text += '    '

# LCD is 16 columns
LCD_COLS = 16

# Clear display
requests.post(f'{API_BASE}/display/clear')
time.sleep(0.5)

print('Starting dual line scrolling... Press Ctrl+C to stop')
print(f'Line 1: {line1_text.strip()}')
print(f'Line 2: {line2_text.strip()}')

pos1 = 0
pos2 = 0
speed = 0.25  # seconds between scrolls

try:
    while True:
        # Get visible text for line 1
        if pos1 + LCD_COLS <= len(line1_text):
            visible1 = line1_text[pos1:pos1 + LCD_COLS]
        else:
            # Wrap around
            visible1 = line1_text[pos1:] + line1_text[:LCD_COLS - (len(line1_text) - pos1)]
        
        # Get visible text for line 2
        if pos2 + LCD_COLS <= len(line2_text):
            visible2 = line2_text[pos2:pos2 + LCD_COLS]
        else:
            # Wrap around
            visible2 = line2_text[pos2:] + line2_text[:LCD_COLS - (len(line2_text) - pos2)]
        
        # Update line 1
        requests.post(f'{API_BASE}/display/text', 
                     json={'text': visible1, 'row': 0, 'col': 0})
        
        # Update line 2
        requests.post(f'{API_BASE}/display/text',
                     json={'text': visible2, 'row': 1, 'col': 0})
        
        # Move scroll positions
        pos1 += 1
        if pos1 >= len(line1_text):
            pos1 = 0
            
        pos2 += 1
        if pos2 >= len(line2_text):
            pos2 = 0
        
        time.sleep(speed)

except KeyboardInterrupt:
    print('\nStopping dual scroll...')
    requests.post(f'{API_BASE}/display/clear')
    print('Display cleared.')
