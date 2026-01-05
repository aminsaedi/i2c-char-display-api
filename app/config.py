import os
import json
from pathlib import Path

class Config:
    """Base configuration"""
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # LCD I2C Configuration
    I2C_ADDRESS = int(os.getenv('I2C_ADDRESS', '0x3F'), 16)
    I2C_BUS = int(os.getenv('I2C_BUS', '1'))
    LCD_COLS = int(os.getenv('LCD_COLS', '16'))
    LCD_ROWS = int(os.getenv('LCD_ROWS', '2'))
    
    # Animation settings
    ANIMATION_SPEED = float(os.getenv('ANIMATION_SPEED', '0.3'))
    
    # Mock mode for testing without hardware
    LCD_MOCK_MODE = os.getenv('LCD_MOCK_MODE', 'false').lower() == 'true'
    
    # Config file path
    CONFIG_FILE = os.getenv('LCD_CONFIG_FILE', '/app/config/lcd_config.json')
    
    @classmethod
    def load_from_file(cls):
        """Load configuration from JSON file if it exists"""
        config_file = Path(cls.CONFIG_FILE)
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    config_data = json.load(f)
                    cls.I2C_ADDRESS = int(config_data.get('i2c_address', cls.I2C_ADDRESS), 16) if isinstance(config_data.get('i2c_address'), str) else config_data.get('i2c_address', cls.I2C_ADDRESS)
                    cls.I2C_BUS = config_data.get('i2c_bus', cls.I2C_BUS)
                    cls.LCD_COLS = config_data.get('lcd_cols', cls.LCD_COLS)
                    cls.LCD_ROWS = config_data.get('lcd_rows', cls.LCD_ROWS)
                    cls.ANIMATION_SPEED = config_data.get('animation_speed', cls.ANIMATION_SPEED)
            except Exception as e:
                print(f"Warning: Could not load config file: {e}")

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LCD_MOCK_MODE = True  # Use mock LCD in development

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LCD_MOCK_MODE = False  # Use real LCD in production

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    LCD_MOCK_MODE = True

# Configuration dictionary
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config(env_name=None):
    """Get configuration based on environment name"""
    if env_name is None:
        env_name = os.getenv('FLASK_ENV', 'development')
    return config_by_name.get(env_name, config_by_name['default'])
