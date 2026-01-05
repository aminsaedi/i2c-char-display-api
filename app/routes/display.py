from flask import Blueprint, request, jsonify, current_app
from app.utils import validate_row, validate_col, validate_text, validate_direction

display_bp = Blueprint('display', __name__)

@display_bp.route('/text', methods=['POST'])
def write_text():
    try:
        data = request.get_json() or {}
        text = validate_text(data.get('text', ''))
        row = validate_row(data.get('row', 0), current_app.config['LCD_ROWS'])
        col = validate_col(data.get('col', 0), current_app.config['LCD_COLS'])
        clear_first = data.get('clear_first', False)
        
        if clear_first:
            current_app.lcd_controller.clear()
        
        print("Writing", text)
        success = current_app.lcd_controller.write_text(text, row, col)
        return jsonify({'success': success, 'message': 'Text written successfully'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/clear', methods=['POST'])
def clear_display():
    try:
        success = current_app.lcd_controller.clear()
        return jsonify({'success': success, 'message': 'Display cleared'}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/home', methods=['POST'])
def home_cursor():
    try:
        success = current_app.lcd_controller.home()
        return jsonify({'success': success, 'message': 'Cursor moved to home'}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/enable', methods=['PUT'])
def set_display_enable():
    try:
        data = request.get_json() or {}
        enabled = data.get('enabled', True)
        success = current_app.lcd_controller.set_display_enabled(enabled)
        return jsonify({'success': success, 'enabled': enabled}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/state', methods=['GET'])
def get_display_state():
    try:
        state = current_app.lcd_controller.get_display_state()
        return jsonify(state), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/line/<int:line_num>', methods=['POST'])
def write_line(line_num):
    try:
        if line_num < 0 or line_num >= current_app.config['LCD_ROWS']:
            return jsonify({'success': False, 'error': f'Line number must be 0-{current_app.config["LCD_ROWS"]-1}'}), 400
        
        data = request.get_json() or {}
        text = validate_text(data.get('text', ''))
        align = data.get('align', 'left')
        
        if align == 'center':
            text = text.center(current_app.config['LCD_COLS'])
        elif align == 'right':
            text = text.rjust(current_app.config['LCD_COLS'])
        else:
            text = text.ljust(current_app.config['LCD_COLS'])
        
        success = current_app.lcd_controller.write_text(text, row=line_num, col=0)
        return jsonify({'success': success, 'message': f'Line {line_num} written'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/shift', methods=['POST'])
def shift_display():
    try:
        data = request.get_json() or {}
        direction = validate_direction(data.get('direction', 'left'))
        amount = int(data.get('amount', 1))
        
        success = current_app.lcd_controller.shift_display(direction, amount)
        return jsonify({'success': success, 'message': f'Display shifted {direction} by {amount}'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/line/<int:line_num>/scroll', methods=['POST'])
def start_line_scroll(line_num):
    """Start scrolling long text on a specific line"""
    try:
        if line_num < 0 or line_num >= current_app.config['LCD_ROWS']:
            return jsonify({
                'success': False,
                'error': f'Line number must be 0-{current_app.config["LCD_ROWS"]-1}'
            }), 400
        
        data = request.get_json() or {}
        text = validate_text(data.get('text', ''))
        speed = float(data.get('speed', 0.3))
        loop = bool(data.get('loop', False))
        
        if speed < 0.05 or speed > 2.0:
            return jsonify({
                'success': False,
                'error': 'Speed must be between 0.05 and 2.0 seconds'
            }), 400
        
        # Get scroll manager from app context
        scroll_manager = current_app.scroll_manager
        success = scroll_manager.start_scroll(line_num, text, speed, loop)
        
        return jsonify({
            'success': success,
            'message': f'Scrolling started on line {line_num}',
            'line': line_num,
            'text': text,
            'speed': speed,
            'loop': loop
        }), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/line/<int:line_num>/scroll/stop', methods=['POST'])
def stop_line_scroll(line_num):
    """Stop scrolling on a specific line"""
    try:
        if line_num < 0 or line_num >= current_app.config['LCD_ROWS']:
            return jsonify({
                'success': False,
                'error': f'Line number must be 0-{current_app.config["LCD_ROWS"]-1}'
            }), 400
        
        scroll_manager = current_app.scroll_manager
        success = scroll_manager.stop_scroll(line_num)
        
        return jsonify({
            'success': success,
            'message': f'Scrolling stopped on line {line_num}',
            'line': line_num
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/scroll/status', methods=['GET'])
def get_scroll_status():
    """Get status of all active scrolls"""
    try:
        scroll_manager = current_app.scroll_manager
        status = scroll_manager.get_status()
        
        return jsonify({
            'success': True,
            'active_scrolls': len(status),
            'scrolls': status
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@display_bp.route('/scroll/stop', methods=['POST'])
def stop_all_scrolls():
    """Stop all active scrolls on all lines"""
    try:
        scroll_manager = current_app.scroll_manager
        success = scroll_manager.stop_all()
        
        return jsonify({
            'success': success,
            'message': 'All scrolls stopped'
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
