from flask import Blueprint, request, jsonify, current_app

backlight_bp = Blueprint('backlight', __name__)

@backlight_bp.route('', methods=['PUT'])
def set_backlight():
    try:
        data = request.get_json() or {}
        enabled = data.get('enabled', True)
        
        success = current_app.lcd_controller.set_backlight(enabled)
        return jsonify({'success': success, 'enabled': enabled}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@backlight_bp.route('', methods=['GET'])
def get_backlight():
    try:
        enabled = current_app.lcd_controller.get_backlight_state()
        return jsonify({'enabled': enabled}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@backlight_bp.route('/toggle', methods=['POST'])
def toggle_backlight():
    try:
        success = current_app.lcd_controller.toggle_backlight()
        enabled = current_app.lcd_controller.get_backlight_state()
        return jsonify({'success': success, 'enabled': enabled}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
