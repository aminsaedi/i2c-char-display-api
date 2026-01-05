from flask import Blueprint, request, jsonify, current_app
from app.utils import validate_row, validate_col, validate_cursor_mode

cursor_bp = Blueprint('cursor', __name__)

@cursor_bp.route('/position', methods=['PUT'])
def set_cursor_position():
    try:
        data = request.get_json() or {}
        row = validate_row(data.get('row', 0), current_app.config['LCD_ROWS'])
        col = validate_col(data.get('col', 0), current_app.config['LCD_COLS'])
        
        success = current_app.lcd_controller.set_cursor_pos(row, col)
        return jsonify({'success': success, 'position': [row, col]}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cursor_bp.route('/position', methods=['GET'])
def get_cursor_position():
    try:
        pos = current_app.lcd_controller.get_cursor_pos()
        return jsonify({'row': pos[0], 'col': pos[1]}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cursor_bp.route('/mode', methods=['PUT'])
def set_cursor_mode():
    try:
        data = request.get_json() or {}
        mode = validate_cursor_mode(data.get('mode', 'hide'))
        
        success = current_app.lcd_controller.set_cursor_mode(mode)
        return jsonify({'success': success, 'mode': mode}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cursor_bp.route('/home', methods=['POST'])
def cursor_home():
    try:
        success = current_app.lcd_controller.home()
        return jsonify({'success': success, 'message': 'Cursor moved to home'}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
