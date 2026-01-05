from flask import Blueprint, request, jsonify, current_app
from app.utils import validate_animation_type, validate_speed

animations_bp = Blueprint('animations', __name__)

@animations_bp.route('/start', methods=['POST'])
def start_animation():
    try:
        data = request.get_json() or {}
        anim_type = validate_animation_type(data.get('type', 'scrolling'))
        params = {k: v for k, v in data.items() if k != 'type'}
        
        success = current_app.animation_manager.start_animation(anim_type, params)
        return jsonify({'success': success, 'animation_type': anim_type}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@animations_bp.route('/stop', methods=['POST'])
def stop_animation():
    try:
        success = current_app.animation_manager.stop_current_animation()
        return jsonify({'success': success, 'message': 'Animation stopped'}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@animations_bp.route('/status', methods=['GET'])
def get_animation_status():
    try:
        status = current_app.animation_manager.get_status()
        return jsonify(status), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@animations_bp.route('/types', methods=['GET'])
def list_animation_types():
    try:
        types = current_app.animation_manager.list_animations()
        return jsonify({'animations': types}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@animations_bp.route('/scrolling', methods=['POST'])
def quick_scrolling():
    try:
        data = request.get_json() or {}
        params = {
            'text': data.get('text', 'Scrolling Text'),
            'direction': data.get('direction', 'left'),
            'speed': validate_speed(data.get('speed', 0.3)),
            'loop': data.get('loop', True),
            'row': data.get('row', 0)
        }
        
        success = current_app.animation_manager.start_animation('scrolling', params)
        return jsonify({'success': success, 'type': 'scrolling'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@animations_bp.route('/marquee', methods=['POST'])
def quick_marquee():
    try:
        data = request.get_json() or {}
        params = {
            'text': data.get('text', 'Marquee Text'),
            'speed': validate_speed(data.get('speed', 0.2)),
            'row': data.get('row', 0)
        }
        
        success = current_app.animation_manager.start_animation('marquee', params)
        return jsonify({'success': success, 'type': 'marquee'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@animations_bp.route('/blink', methods=['POST'])
def quick_blink():
    try:
        data = request.get_json() or {}
        params = {
            'text': data.get('text', 'BLINK'),
            'interval': data.get('interval', 0.5),
            'count': data.get('count', 10),
            'row': data.get('row', 0)
        }
        
        success = current_app.animation_manager.start_animation('blink', params)
        return jsonify({'success': success, 'type': 'blink'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@animations_bp.route('/reveal', methods=['POST'])
def quick_reveal():
    try:
        data = request.get_json() or {}
        params = {
            'text': data.get('text', 'Revealing...'),
            'speed': validate_speed(data.get('speed', 0.1)),
            'row': data.get('row', 0),
            'col': data.get('col', 0)
        }
        
        success = current_app.animation_manager.start_animation('reveal', params)
        return jsonify({'success': success, 'type': 'reveal'}), 200
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
