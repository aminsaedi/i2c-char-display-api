from flask import Blueprint, request, jsonify, current_app
from app.utils import (validate_custom_char_location, validate_bitmap, 
                       validate_row, validate_col, get_preset_chars, get_preset_bitmap)

custom_chars_bp = Blueprint('custom_chars', __name__)

@custom_chars_bp.route('/<int:location>', methods=['POST'])
def create_custom_char(location):
    try:
        validate_custom_char_location(location)
        data = request.get_json() or {}
        bitmap = validate_bitmap(data.get('bitmap', []))
        
        success = current_app.lcd_controller.create_custom_char(location, bitmap)
        return jsonify({'success': success, 'location': location, 'message': 'Custom character created'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@custom_chars_bp.route('/<int:location>', methods=['GET'])
def get_custom_char(location):
    try:
        validate_custom_char_location(location)
        bitmap = current_app.lcd_controller.get_custom_char(location)
        
        if bitmap is None:
            return jsonify({'success': False, 'error': 'No custom character at this location'}), 404
        
        return jsonify({'location': location, 'bitmap': bitmap}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@custom_chars_bp.route('/<int:location>/display', methods=['POST'])
def display_custom_char(location):
    try:
        validate_custom_char_location(location)
        data = request.get_json() or {}
        row = validate_row(data.get('row', 0), current_app.config['LCD_ROWS'])
        col = validate_col(data.get('col', 0), current_app.config['LCD_COLS'])
        
        success = current_app.lcd_controller.write_custom_char(location, row, col)
        return jsonify({'success': success, 'message': f'Custom character {location} displayed'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@custom_chars_bp.route('/presets', methods=['GET'])
def list_presets():
    try:
        presets = get_preset_chars()
        preset_data = []
        for name in presets:
            bitmap = get_preset_bitmap(name)
            preset_data.append({'name': name, 'bitmap': bitmap})
        
        return jsonify({'presets': preset_data}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@custom_chars_bp.route('/preset/<string:preset_name>', methods=['POST'])
def load_preset(preset_name):
    try:
        data = request.get_json() or {}
        location = validate_custom_char_location(data.get('location', 0))
        
        bitmap = get_preset_bitmap(preset_name)
        if bitmap is None:
            return jsonify({'success': False, 'error': f'Preset "{preset_name}" not found'}), 404
        
        success = current_app.lcd_controller.create_custom_char(location, bitmap)
        return jsonify({'success': success, 'name': preset_name, 'location': location}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
