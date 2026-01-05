from flask import Blueprint, request, jsonify, current_app
from app import get_app_start_time
from smbus2 import SMBus
import time

system_bp = Blueprint('system', __name__)

@system_bp.route('/health', methods=['GET'])
def health_check():
    try:
        uptime = int(time.time() - get_app_start_time()) if get_app_start_time() else 0
        lcd_connected = not current_app.config['LCD_MOCK_MODE']
        
        return jsonify({
            'status': 'healthy',
            'lcd_connected': lcd_connected,
            'uptime': uptime
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@system_bp.route('/info', methods=['GET'])
def system_info():
    try:
        return jsonify({
            'i2c_address': f"0x{current_app.config['I2C_ADDRESS']:02X}",
            'bus': current_app.config['I2C_BUS'],
            'cols': current_app.config['LCD_COLS'],
            'rows': current_app.config['LCD_ROWS'],
            'mock_mode': current_app.config['LCD_MOCK_MODE'],
            'version': '1.0.0'
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@system_bp.route('/i2c-scan', methods=['GET'])
def i2c_scan():
    try:
        if current_app.config['LCD_MOCK_MODE']:
            return jsonify({'devices': ['0x3F (mock)'], 'warning': 'Running in mock mode'}), 200
        
        devices = []
        try:
            with SMBus(current_app.config['I2C_BUS']) as bus:
                for address in range(0x03, 0x78):
                    try:
                        bus.read_byte(address)
                        devices.append(f"0x{address:02X}")
                    except:
                        pass
        except Exception as e:
            return jsonify({'success': False, 'error': f'I2C scan failed: {str(e)}'}), 500
        
        return jsonify({'devices': devices}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@system_bp.route('/reset', methods=['POST'])
def reset_lcd():
    try:
        success = current_app.lcd_controller.reset()
        return jsonify({'success': success, 'message': 'LCD reset to default state'}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
