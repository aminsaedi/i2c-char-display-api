from flask import Flask, jsonify
from flask_cors import CORS
from app.config import get_config
from app.lcd_controller import get_lcd_controller, get_scroll_manager
from app.animations import AnimationManager
import os
import time

# Global instances
lcd_controller = None
animation_manager = None
scroll_manager = None
app_start_time = None

def create_app(config_name=None):
    """Flask application factory"""
    global lcd_controller, animation_manager, scroll_manager, app_start_time
    
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'production')
    
    config_class = get_config(config_name)
    app.config.from_object(config_class)
    
    # Load config from file if exists
    config_class.load_from_file()
    
    # Initialize CORS
    CORS(app)
    
    # Initialize LCD controller
    lcd_controller = get_lcd_controller(
        i2c_address=app.config['I2C_ADDRESS'],
        bus=app.config['I2C_BUS'],
        cols=app.config['LCD_COLS'],
        rows=app.config['LCD_ROWS'],
        mock_mode=app.config['LCD_MOCK_MODE']
    )
    
    # Initialize animation manager
    animation_manager = AnimationManager(lcd_controller)
    
    # Initialize scroll manager
    scroll_manager = get_scroll_manager(lcd_controller)
    
    # Store app start time
    app_start_time = time.time()
    
    # Make instances available to routes
    app.lcd_controller = lcd_controller
    app.animation_manager = animation_manager
    app.scroll_manager = scroll_manager
    
    # Register blueprints
    from app.routes import register_blueprints
    register_blueprints(app)
    
    # Error handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'success': False, 'error': 'Bad request', 'message': str(error)}), 400
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'success': False, 'error': 'Not found', 'message': str(error)}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'success': False, 'error': 'Internal server error', 'message': str(error)}), 500
    
    # Health check route
    @app.route('/health')
    def health():
        return jsonify({'status': 'healthy', 'uptime': int(time.time() - app_start_time)})
    
    return app

def get_app_start_time():
    """Get application start time"""
    return app_start_time
