import threading
import time
from typing import List, Tuple, Optional
from RPLCD.i2c import CharLCD
# CursorMode constants
CURSOR_MODE_HIDE = 0x00
CURSOR_MODE_LINE = 0x02
CURSOR_MODE_BLINK = 0x03

class MockLCD:
    def __init__(self, *args, **kwargs):
        self.cols = kwargs.get('cols', 16)
        self.rows = kwargs.get('rows', 2)
        self.display_content = [[' ' * self.cols] for _ in range(self.rows)]
        self.cursor_pos = (0, 0)
        self.backlight = True
        self.display_enabled = True
        self.cursor_mode = 'hide'
    
    def write_string(self, text):
        row, col = self.cursor_pos
        if row < self.rows:
            current_line = list(self.display_content[row])
            for i, char in enumerate(text):
                if col + i < self.cols:
                    current_line[col + i] = char
            self.display_content[row] = ''.join(current_line)
    
    def clear(self):
        self.display_content = [[' ' * self.cols] for _ in range(self.rows)]
        self.cursor_pos = (0, 0)
    
    def home(self):
        self.cursor_pos = (0, 0)
    
    def close(self):
        pass

class LCDController:
    def __init__(self, i2c_address=0x3F, bus=1, cols=16, rows=2, mock_mode=False):
        self.i2c_address = i2c_address
        self.bus = bus
        self.cols = cols
        self.rows = rows
        self.mock_mode = mock_mode
        self.lock = threading.Lock()
        
        self.backlight_state = True
        self.display_enabled = True
        self.cursor_position = (0, 0)
        self.current_cursor_mode = 'hide'
        self.custom_chars = {}
        
        self._init_lcd()
    
    def _init_lcd(self):
        try:
            if self.mock_mode:
                self.lcd = MockLCD(cols=self.cols, rows=self.rows)
                print("LCD Controller initialized in MOCK mode")
            else:
                self.lcd = CharLCD(
                    i2c_expander='PCF8574',
                    address=self.i2c_address,
                    port=self.bus,
                    cols=self.cols,
                    rows=self.rows,
                    dotsize=8,
                    charmap='A02',
                    auto_linebreaks=True,
                    backlight_enabled=True
                )
                print(f"LCD Controller initialized at address 0x{self.i2c_address:02X}")
        except Exception as e:
            print(f"Error initializing LCD: {e}")
            self.mock_mode = True
            self.lcd = MockLCD(cols=self.cols, rows=self.rows)
    
    def _set_cursor_pos_internal(self, row: int, col: int):
        """Internal method - does not acquire lock"""
        if row >= self.rows or col >= self.cols:
            raise ValueError(f"Position out of range: row={row}, col={col}")
        
        if hasattr(self.lcd, 'cursor_pos'):
            self.lcd.cursor_pos = (row, col)
        else:
            self.lcd.cursor_pos = (row, col)
        
        self.cursor_position = (row, col)
    
    def write_text(self, text: str, row: int = 0, col: int = 0) -> bool:
        with self.lock:
            try:
                self._set_cursor_pos_internal(row, col)
                self.lcd.write_string(text)
                return True
            except Exception as e:
                print(f"Error writing text: {e}")
                return False
    
    def clear(self) -> bool:
        with self.lock:
            try:
                self.lcd.clear()
                self.cursor_position = (0, 0)
                return True
            except Exception as e:
                print(f"Error clearing display: {e}")
                return False
    
    def home(self) -> bool:
        with self.lock:
            try:
                self.lcd.home()
                self.cursor_position = (0, 0)
                return True
            except Exception as e:
                print(f"Error homing cursor: {e}")
                return False
    
    def set_cursor_pos(self, row: int, col: int) -> bool:
        with self.lock:
            try:
                self._set_cursor_pos_internal(row, col)
                return True
            except Exception as e:
                print(f"Error setting cursor position: {e}")
                return False
    
    def get_cursor_pos(self) -> Tuple[int, int]:
        return self.cursor_position
    
    def set_cursor_mode(self, mode: str) -> bool:
        with self.lock:
            try:
                mode_map = {'hide': CURSOR_MODE_HIDE, 'line': CURSOR_MODE_LINE, 'blink': CURSOR_MODE_BLINK}
                if mode not in mode_map:
                    raise ValueError(f"Invalid cursor mode: {mode}")
                
                if hasattr(self.lcd, 'cursor_mode'):
                    self.lcd.cursor_mode = mode_map[mode]
                else:
                    self.lcd.cursor_mode = mode
                
                self.current_cursor_mode = mode
                return True
            except Exception as e:
                print(f"Error setting cursor mode: {e}")
                return False
    
    def set_backlight(self, enabled: bool) -> bool:
        with self.lock:
            try:
                if hasattr(self.lcd, 'backlight_enabled'):
                    self.lcd.backlight_enabled = enabled
                else:
                    self.lcd.backlight = enabled
                
                self.backlight_state = enabled
                return True
            except Exception as e:
                print(f"Error setting backlight: {e}")
                return False
    
    def get_backlight_state(self) -> bool:
        return self.backlight_state
    
    def toggle_backlight(self) -> bool:
        new_state = not self.backlight_state
        return self.set_backlight(new_state)
    
    def set_display_enabled(self, enabled: bool) -> bool:
        with self.lock:
            try:
                if hasattr(self.lcd, 'display_enabled'):
                    self.lcd.display_enabled = enabled
                else:
                    self.lcd.display_enabled = enabled
                
                self.display_enabled = enabled
                return True
            except Exception as e:
                print(f"Error setting display enabled: {e}")
                return False
    
    def shift_display(self, direction: str, amount: int = 1) -> bool:
        with self.lock:
            try:
                if direction not in ['left', 'right']:
                    raise ValueError(f"Invalid direction: {direction}")
                
                for _ in range(abs(amount)):
                    if hasattr(self.lcd, 'shift_display'):
                        shift_val = -1 if direction == 'left' else 1
                        self.lcd.shift_display(shift_val)
                
                return True
            except Exception as e:
                print(f"Error shifting display: {e}")
                return False
    
    def create_custom_char(self, location: int, bitmap: List[int]) -> bool:
        with self.lock:
            try:
                if location < 0 or location > 7:
                    raise ValueError(f"Location must be 0-7, got {location}")
                if len(bitmap) != 8:
                    raise ValueError(f"Bitmap must have 8 bytes, got {len(bitmap)}")
                
                if hasattr(self.lcd, 'create_char'):
                    self.lcd.create_char(location, tuple(bitmap))
                
                self.custom_chars[location] = bitmap
                return True
            except Exception as e:
                print(f"Error creating custom character: {e}")
                return False
    
    def write_custom_char(self, location: int, row: int, col: int) -> bool:
        with self.lock:
            try:
                if location < 0 or location > 7:
                    raise ValueError(f"Location must be 0-7, got {location}")
                
                self._set_cursor_pos_internal(row, col)
                
                if hasattr(self.lcd, 'write'):
                    self.lcd.write(location)
                else:
                    self.lcd.write_string(chr(location))
                
                return True
            except Exception as e:
                print(f"Error writing custom character: {e}")
                return False
    
    def get_custom_char(self, location: int) -> Optional[List[int]]:
        return self.custom_chars.get(location)
    
    def get_display_state(self) -> dict:
        return {
            'enabled': self.display_enabled,
            'backlight': self.backlight_state,
            'cursor_pos': list(self.cursor_position),
            'cursor_mode': self.current_cursor_mode,
            'custom_chars': list(self.custom_chars.keys()),
            'mock_mode': self.mock_mode
        }
    
    def reset(self) -> bool:
        try:
            self.clear()
            self.home()
            self.set_backlight(True)
            self.set_display_enabled(True)
            self.set_cursor_mode('hide')
            return True
        except Exception as e:
            print(f"Error resetting LCD: {e}")
            return False
    
    def close(self):
        with self.lock:
            if hasattr(self.lcd, 'close'):
                self.lcd.close()

_lcd_instance = None
_lcd_lock = threading.Lock()

def get_lcd_controller(i2c_address=0x3F, bus=1, cols=16, rows=2, mock_mode=False):
    global _lcd_instance
    with _lcd_lock:
        if _lcd_instance is None:
            _lcd_instance = LCDController(i2c_address, bus, cols, rows, mock_mode)
        return _lcd_instance

class LineScrollManager:
    """Manages independent scrolling text on each LCD line"""
    
    def __init__(self, lcd_controller):
        self.lcd = lcd_controller
        self.scroll_threads = {}  # {line_num: {'thread': thread, 'stop_event': event, 'text': text, ...}}
        self.lock = threading.Lock()
    
    def start_scroll(self, line_num: int, text: str, speed: float = 0.3, loop: bool = False) -> bool:
        """Start scrolling text on a specific line"""
        try:
            if line_num >= self.lcd.rows:
                raise ValueError(f"Line number {line_num} out of range (0-{self.lcd.rows-1})")
            
            # Stop existing scroll on this line if any
            self.stop_scroll(line_num)
            
            # Create new scroll thread
            stop_event = threading.Event()
            thread = threading.Thread(
                target=self._scroll_worker,
                args=(line_num, text, speed, loop, stop_event),
                daemon=True
            )
            
            with self.lock:
                self.scroll_threads[line_num] = {
                    'thread': thread,
                    'stop_event': stop_event,
                    'text': text,
                    'speed': speed,
                    'loop': loop
                }
            
            thread.start()
            return True
        except Exception as e:
            print(f"Error starting scroll on line {line_num}: {e}")
            return False
    
    def _scroll_worker(self, line_num: int, text: str, speed: float, loop: bool, stop_event: threading.Event):
        """Worker thread that handles the scrolling animation"""
        cols = self.lcd.cols
        
        # If text fits on screen, just display it
        if len(text) <= cols:
            self.lcd.write_text(text.ljust(cols), row=line_num, col=0)
            return
        
        # Add padding for smooth scrolling
        padded_text = text + " " * cols
        
        while not stop_event.is_set():
            for i in range(len(text) + 1):
                if stop_event.is_set():
                    break
                
                # Extract visible window
                visible = padded_text[i:i + cols]
                if len(visible) < cols:
                    visible = visible.ljust(cols)
                
                # Write to LCD
                self.lcd.write_text(visible, row=line_num, col=0)
                time.sleep(speed)
            
            if not loop:
                break
    
    def stop_scroll(self, line_num: int) -> bool:
        """Stop scrolling on a specific line"""
        try:
            with self.lock:
                if line_num in self.scroll_threads:
                    scroll_info = self.scroll_threads[line_num]
                    scroll_info['stop_event'].set()
                    scroll_info['thread'].join(timeout=2)
                    del self.scroll_threads[line_num]
            return True
        except Exception as e:
            print(f"Error stopping scroll on line {line_num}: {e}")
            return False
    
    def stop_all(self) -> bool:
        """Stop all active scrolls"""
        try:
            with self.lock:
                # Signal all threads to stop
                for scroll_info in self.scroll_threads.values():
                    scroll_info['stop_event'].set()
                
                # Wait for all threads to finish
                for scroll_info in self.scroll_threads.values():
                    scroll_info['thread'].join(timeout=2)
                
                self.scroll_threads.clear()
            return True
        except Exception as e:
            print(f"Error stopping all scrolls: {e}")
            return False
    
    def get_status(self) -> dict:
        """Get status of all active scrolls"""
        with self.lock:
            status = {}
            for line_num, info in self.scroll_threads.items():
                status[str(line_num)] = {
                    'text': info['text'],
                    'speed': info['speed'],
                    'loop': info['loop'],
                    'active': info['thread'].is_alive()
                }
            return status

# Global scroll manager instance
_scroll_manager_instance = None
_scroll_manager_lock = threading.Lock()

def get_scroll_manager(lcd_controller=None):
    """Get or create the global scroll manager instance"""
    global _scroll_manager_instance
    with _scroll_manager_lock:
        if _scroll_manager_instance is None:
            if lcd_controller is None:
                lcd_controller = get_lcd_controller()
            _scroll_manager_instance = LineScrollManager(lcd_controller)
        return _scroll_manager_instance
