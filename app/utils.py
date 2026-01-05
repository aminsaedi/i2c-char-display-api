from functools import wraps
from flask import request, jsonify

def validate_row(row, max_rows=2):
    """Validate row number"""
    if not isinstance(row, int) or row < 0 or row >= max_rows:
        raise ValueError(f"Row must be between 0 and {max_rows-1}")
    return row

def validate_col(col, max_cols=16):
    """Validate column number"""
    if not isinstance(col, int) or col < 0 or col >= max_cols:
        raise ValueError(f"Column must be between 0 and {max_cols-1}")
    return col

def validate_text(text, max_length=16):
    """Validate text string"""
    if not isinstance(text, str):
        raise ValueError("Text must be a string")
    return text

def validate_cursor_mode(mode):
    """Validate cursor mode"""
    valid_modes = ['hide', 'line', 'blink']
    if mode not in valid_modes:
        raise ValueError(f"Cursor mode must be one of: {', '.join(valid_modes)}")
    return mode

def validate_direction(direction):
    """Validate direction"""
    valid_directions = ['left', 'right']
    if direction not in valid_directions:
        raise ValueError(f"Direction must be one of: {', '.join(valid_directions)}")
    return direction

def validate_bitmap(bitmap):
    """Validate custom character bitmap"""
    if not isinstance(bitmap, list) or len(bitmap) != 8:
        raise ValueError("Bitmap must be a list of 8 integers")
    
    for byte in bitmap:
        if not isinstance(byte, int) or byte < 0 or byte > 31:
            raise ValueError("Each bitmap byte must be an integer between 0 and 31")
    
    return bitmap

def validate_custom_char_location(location):
    """Validate custom character location (0-7)"""
    if not isinstance(location, int) or location < 0 or location > 7:
        raise ValueError("Custom character location must be between 0 and 7")
    return location

def validate_animation_type(anim_type):
    """Validate animation type"""
    valid_types = ['scrolling', 'marquee', 'reveal', 'blink', 'wave', 'backlight_fade']
    if anim_type not in valid_types:
        raise ValueError(f"Animation type must be one of: {', '.join(valid_types)}")
    return anim_type

def validate_speed(speed):
    """Validate animation speed (0.1 - 2.0)"""
    if not isinstance(speed, (int, float)) or speed < 0.1 or speed > 2.0:
        raise ValueError("Speed must be a number between 0.1 and 2.0")
    return float(speed)

# Custom character presets
CUSTOM_CHAR_PRESETS = {
    'heart': [0x00, 0x0A, 0x1F, 0x1F, 0x0E, 0x04, 0x00, 0x00],
    'smiley': [0x00, 0x0A, 0x0A, 0x00, 0x11, 0x0E, 0x00, 0x00],
    'arrow_up': [0x04, 0x0E, 0x1F, 0x04, 0x04, 0x04, 0x04, 0x00],
    'arrow_down': [0x04, 0x04, 0x04, 0x04, 0x1F, 0x0E, 0x04, 0x00],
    'arrow_left': [0x00, 0x04, 0x08, 0x1F, 0x08, 0x04, 0x00, 0x00],
    'arrow_right': [0x00, 0x04, 0x02, 0x1F, 0x02, 0x04, 0x00, 0x00],
    'battery_full': [0x0E, 0x1F, 0x1F, 0x1F, 0x1F, 0x1F, 0x1F, 0x0E],
    'battery_half': [0x0E, 0x11, 0x11, 0x1F, 0x1F, 0x1F, 0x1F, 0x0E],
    'battery_empty': [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    'bell': [0x04, 0x0E, 0x0E, 0x0E, 0x1F, 0x00, 0x04, 0x00],
    'check': [0x00, 0x01, 0x03, 0x16, 0x1C, 0x08, 0x00, 0x00],
    'cross': [0x00, 0x1B, 0x0E, 0x04, 0x0E, 0x1B, 0x00, 0x00],
}

def get_preset_chars():
    """Get all preset custom characters"""
    return list(CUSTOM_CHAR_PRESETS.keys())

def get_preset_bitmap(name):
    """Get preset character bitmap by name"""
    return CUSTOM_CHAR_PRESETS.get(name)
