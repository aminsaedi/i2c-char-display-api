import threading
import time
from typing import Optional
from abc import ABC, abstractmethod

class BaseAnimation(ABC):
    """Base class for all animations"""
    
    def __init__(self, lcd_controller, config=None):
        self.lcd = lcd_controller
        self.config = config or {}
        self.running = False
        self.thread = None
    
    @abstractmethod
    def _run(self):
        """Animation implementation - must be overridden"""
        pass
    
    def start(self):
        """Start the animation in a separate thread"""
        if self.running:
            return False
        
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        return True
    
    def stop(self):
        """Stop the animation"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
        return True
    
    def is_running(self) -> bool:
        """Check if animation is running"""
        return self.running

class ScrollingTextAnimation(BaseAnimation):
    """Scroll text horizontally across the display"""
    
    def _run(self):
        text = self.config.get('text', 'Scrolling Text')
        direction = self.config.get('direction', 'left')
        speed = self.config.get('speed', 0.3)
        loop = self.config.get('loop', True)
        row = self.config.get('row', 0)
        
        # Add padding for smooth scrolling
        if direction == 'left':
            display_text = text + '    '
        else:
            display_text = '    ' + text
        
        pos = 0
        max_pos = len(display_text) - self.lcd.cols
        
        while self.running:
            if direction == 'left':
                visible_text = display_text[pos:pos + self.lcd.cols]
            else:
                visible_text = display_text[max_pos - pos:max_pos - pos + self.lcd.cols]
            
            self.lcd.write_text(visible_text.ljust(self.lcd.cols), row=row, col=0)
            time.sleep(speed)
            
            pos += 1
            if pos > max_pos:
                if loop:
                    pos = 0
                else:
                    break
        
        self.running = False

class MarqueeAnimation(BaseAnimation):
    """Continuous scrolling marquee effect"""
    
    def _run(self):
        text = self.config.get('text', 'Marquee Text')
        speed = self.config.get('speed', 0.2)
        row = self.config.get('row', 0)
        
        # Create scrolling text with separator
        separator = '  ***  '
        display_text = text + separator
        
        pos = 0
        
        while self.running:
            # Wrap around
            extended_text = display_text + display_text
            visible_text = extended_text[pos:pos + self.lcd.cols]
            
            self.lcd.write_text(visible_text, row=row, col=0)
            time.sleep(speed)
            
            pos += 1
            if pos >= len(display_text):
                pos = 0
        
        self.running = False

class CharacterRevealAnimation(BaseAnimation):
    """Typewriter effect - reveal text character by character"""
    
    def _run(self):
        text = self.config.get('text', 'Revealing...')
        speed = self.config.get('speed', 0.1)
        row = self.config.get('row', 0)
        col = self.config.get('col', 0)
        
        # Clear the line first
        self.lcd.write_text(' ' * self.lcd.cols, row=row, col=0)
        
        for i, char in enumerate(text):
            if not self.running:
                break
            
            self.lcd.write_text(char, row=row, col=col + i)
            time.sleep(speed)
        
        self.running = False

class BlinkingTextAnimation(BaseAnimation):
    """Blink text using display enable/disable"""
    
    def _run(self):
        text = self.config.get('text', 'BLINK')
        interval = self.config.get('interval', 0.5)
        count = self.config.get('count', 10)  # Number of blinks, -1 for infinite
        row = self.config.get('row', 0)
        
        # Write text first
        self.lcd.write_text(text.center(self.lcd.cols), row=row, col=0)
        
        blinks = 0
        while self.running and (count == -1 or blinks < count):
            # Blink using display enable
            self.lcd.set_display_enabled(False)
            time.sleep(interval)
            
            if not self.running:
                break
            
            self.lcd.set_display_enabled(True)
            time.sleep(interval)
            
            blinks += 1
        
        # Ensure display is on when done
        self.lcd.set_display_enabled(True)
        self.running = False

class WaveAnimation(BaseAnimation):
    """Wave effect using display shifting"""
    
    def _run(self):
        text = self.config.get('text', 'WAVE')
        speed = self.config.get('speed', 0.2)
        cycles = self.config.get('cycles', 3)
        row = self.config.get('row', 0)
        
        # Center the text
        self.lcd.write_text(text.center(self.lcd.cols), row=row, col=0)
        time.sleep(0.5)
        
        for _ in range(cycles):
            if not self.running:
                break
            
            # Shift right
            for i in range(3):
                if not self.running:
                    break
                self.lcd.shift_display('right', 1)
                time.sleep(speed)
            
            # Shift left
            for i in range(6):
                if not self.running:
                    break
                self.lcd.shift_display('left', 1)
                time.sleep(speed)
            
            # Back to center
            for i in range(3):
                if not self.running:
                    break
                self.lcd.shift_display('right', 1)
                time.sleep(speed)
        
        self.running = False

class BacklightFadeAnimation(BaseAnimation):
    """Fade backlight in/out using on/off with timing"""
    
    def _run(self):
        interval = self.config.get('interval', 0.1)
        cycles = self.config.get('cycles', 3)
        
        for _ in range(cycles):
            if not self.running:
                break
            
            # Fade out (simulate with quick blinks)
            for i in range(5):
                if not self.running:
                    break
                self.lcd.set_backlight(False)
                time.sleep(interval * (i + 1) / 5)
                self.lcd.set_backlight(True)
                time.sleep(interval * (5 - i) / 5)
            
            # Stay off
            self.lcd.set_backlight(False)
            time.sleep(interval * 3)
            
            # Fade in
            for i in range(5):
                if not self.running:
                    break
                self.lcd.set_backlight(True)
                time.sleep(interval * (i + 1) / 5)
                self.lcd.set_backlight(False)
                time.sleep(interval * (5 - i) / 5)
            
            # Stay on
            self.lcd.set_backlight(True)
            time.sleep(interval * 3)
        
        # Ensure backlight is on when done
        self.lcd.set_backlight(True)
        self.running = False

class AnimationManager:
    """Manage animations - only one can run at a time"""
    
    ANIMATION_TYPES = {
        'scrolling': ScrollingTextAnimation,
        'marquee': MarqueeAnimation,
        'reveal': CharacterRevealAnimation,
        'blink': BlinkingTextAnimation,
        'wave': WaveAnimation,
        'backlight_fade': BacklightFadeAnimation
    }
    
    def __init__(self, lcd_controller):
        self.lcd = lcd_controller
        self.current_animation = None
        self.lock = threading.Lock()
    
    def start_animation(self, animation_type: str, params: dict) -> bool:
        """Start an animation"""
        with self.lock:
            # Stop current animation if running
            if self.current_animation and self.current_animation.is_running():
                self.current_animation.stop()
            
            # Get animation class
            animation_class = self.ANIMATION_TYPES.get(animation_type)
            if not animation_class:
                return False
            
            # Create and start animation
            self.current_animation = animation_class(self.lcd, params)
            return self.current_animation.start()
    
    def stop_current_animation(self) -> bool:
        """Stop the currently running animation"""
        with self.lock:
            if self.current_animation:
                result = self.current_animation.stop()
                self.current_animation = None
                return result
            return True
    
    def get_status(self) -> dict:
        """Get current animation status"""
        if self.current_animation and self.current_animation.is_running():
            return {
                'running': True,
                'type': self.current_animation.__class__.__name__.replace('Animation', '').lower(),
                'config': self.current_animation.config
            }
        return {'running': False}
    
    def list_animations(self) -> list:
        """List available animation types"""
        return list(self.ANIMATION_TYPES.keys())
