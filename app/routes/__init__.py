from flask import Blueprint

def register_blueprints(app):
    """Register all blueprints with the Flask app"""
    from app.routes.display import display_bp
    from app.routes.cursor import cursor_bp
    from app.routes.backlight import backlight_bp
    from app.routes.custom_chars import custom_chars_bp
    from app.routes.animations_routes import animations_bp
    from app.routes.system import system_bp
    
    app.register_blueprint(display_bp, url_prefix='/api/display')
    app.register_blueprint(cursor_bp, url_prefix='/api/cursor')
    app.register_blueprint(backlight_bp, url_prefix='/api/backlight')
    app.register_blueprint(custom_chars_bp, url_prefix='/api/custom-chars')
    app.register_blueprint(animations_bp, url_prefix='/api/animations')
    app.register_blueprint(system_bp, url_prefix='/api/system')
