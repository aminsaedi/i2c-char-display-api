# LCD 1602 I2C REST API

A production-ready Flask REST API to control LCD 1602 I2C displays on Raspberry Pi with Docker deployment. Exposes ALL LCD 1602 capabilities through RESTful endpoints with pre-configured animations.

## Features

- **36 REST API Endpoints** covering all LCD 1602 features
- **6 Pre-configured Animations** (scrolling, marquee, blink, reveal, wave, backlight fade)
- **Custom Character Support** with 12 preset characters
- **Thread-Safe Operations** for concurrent requests
- **Docker Deployment** with docker-compose
- **Mock Mode** for testing without hardware
- **Health Monitoring** with health check endpoints

## Hardware Requirements

- Raspberry Pi (any model with I2C support)
- LCD 1602 I2C module (HD44780 compatible)
- I2C address: 0x3F (configurable)

## Quick Start

### Docker Deployment (Recommended)

```bash
# Clone/navigate to project directory
cd ~/lcd-api

# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Native Python Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run development server
FLASK_ENV=production python run.py

# Or with gunicorn (production)
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

## API Endpoints Reference

Base URL: `http://localhost:5000`

### Display Operations

#### POST /api/display/text
Write text to display at specified position.

```bash
# Basic text write
curl -X POST http://localhost:5000/api/display/text \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello World", "row": 0, "col": 0}'

# Write and clear first
curl -X POST http://localhost:5000/api/display/text \
  -H "Content-Type: application/json" \
  -d '{"text": "New Message", "row": 0, "col": 0, "clear_first": true}'
```

#### POST /api/display/clear
Clear entire display.

```bash
curl -X POST http://localhost:5000/api/display/clear
```

#### POST /api/display/home
Reset cursor to home position (0,0).

```bash
curl -X POST http://localhost:5000/api/display/home
```

#### PUT /api/display/enable
Enable or disable display (keeps backlight state).

```bash
# Disable display
curl -X PUT http://localhost:5000/api/display/enable \
  -H "Content-Type: application/json" \
  -d '{"enabled": false}'

# Enable display
curl -X PUT http://localhost:5000/api/display/enable \
  -H "Content-Type: application/json" \
  -d '{"enabled": true}'
```

#### GET /api/display/state
Get current display state.

```bash
curl http://localhost:5000/api/display/state
```

#### POST /api/display/line/{line_num}
Write to specific line (0 or 1) with alignment.

```bash
# Left aligned (default)
curl -X POST http://localhost:5000/api/display/line/0 \
  -H "Content-Type: application/json" \
  -d '{"text": "Line 1", "align": "left"}'

# Center aligned
curl -X POST http://localhost:5000/api/display/line/1 \
  -H "Content-Type: application/json" \
  -d '{"text": "Centered", "align": "center"}'

# Right aligned
curl -X POST http://localhost:5000/api/display/line/1 \
  -H "Content-Type: application/json" \
  -d '{"text": "Right", "align": "right"}'
```

#### POST /api/display/shift
Shift display content left or right.

```bash
# Shift left by 1
curl -X POST http://localhost:5000/api/display/shift \
  -H "Content-Type: application/json" \
  -d '{"direction": "left", "amount": 1}'

# Shift right by 3
curl -X POST http://localhost:5000/api/display/shift \
  -H "Content-Type: application/json" \
  -d '{"direction": "right", "amount": 3}'
```


### Auto-Scroll for Long Text

The API supports automatic scrolling for text longer than the display width (16 characters). Each line can scroll independently with configurable speed and loop settings.

#### POST /api/display/line/{line_num}/scroll
Start automatic scrolling on a specific line (0 or 1).

**Parameters:**
- `text` (string, required): Text to display and scroll
- `speed` (float, optional): Scroll speed in seconds (0.05-2.0, default: 0.3)
- `loop` (boolean, optional): Loop continuously (default: false)

**Examples:**

```bash
# Start looping scroll on line 0
curl -X POST http://localhost:5000/api/display/line/0/scroll \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This is a long scrolling message that will continuously scroll!",
    "speed": 0.25,
    "loop": true
  }'

# Start one-time scroll on line 1 (scrolls once and stops)
curl -X POST http://localhost:5000/api/display/line/1/scroll \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This scrolls once and stops automatically!",
    "speed": 0.2,
    "loop": false
  }'

# Scroll both lines independently (different messages, different speeds)
curl -X POST http://localhost:5000/api/display/line/0/scroll \
  -H "Content-Type: application/json" \
  -d '{"text": "Line 0: Fast scrolling message here!", "speed": 0.2, "loop": true}'

curl -X POST http://localhost:5000/api/display/line/1/scroll \
  -H "Content-Type: application/json" \
  -d '{"text": "Line 1: Slower scroll with different content", "speed": 0.35, "loop": true}'
```

#### POST /api/display/line/{line_num}/scroll/stop
Stop scrolling on a specific line.

```bash
# Stop scrolling on line 0
curl -X POST http://localhost:5000/api/display/line/0/scroll/stop

# Stop scrolling on line 1
curl -X POST http://localhost:5000/api/display/line/1/scroll/stop
```

#### GET /api/display/scroll/status
Get status of all active scrolling operations.

```bash
curl http://localhost:5000/api/display/scroll/status
```

**Response:**
```json
{
  "success": true,
  "active_scrolls": 2,
  "scrolls": {
    "0": {
      "text": "Line 0: Fast scrolling message here!",
      "speed": 0.2,
      "loop": true,
      "active": true
    },
    "1": {
      "text": "Line 1: Slower scroll with different content",
      "speed": 0.35,
      "loop": true,
      "active": true
    }
  }
}
```

#### POST /api/display/scroll/stop
Stop all active scrolling operations on all lines.

```bash
curl -X POST http://localhost:5000/api/display/scroll/stop
```

**Use Cases:**
- Display news tickers or stock prices with continuous scrolling
- Show long notification messages that exceed 16 characters
- Create dual-line scrolling displays with different content on each line
- One-time scroll for important messages (loop=false)

### Cursor Control

#### PUT /api/cursor/position
Set cursor position (row, col).

```bash
curl -X PUT http://localhost:5000/api/cursor/position \
  -H "Content-Type: application/json" \
  -d '{"row": 1, "col": 5}'
```

#### GET /api/cursor/position
Get current cursor position.

```bash
curl http://localhost:5000/api/cursor/position
```

#### PUT /api/cursor/mode
Set cursor visibility mode: hide, line, or blink.

```bash
# Hide cursor
curl -X PUT http://localhost:5000/api/cursor/mode \
  -H "Content-Type: application/json" \
  -d '{"mode": "hide"}'

# Line cursor (underline)
curl -X PUT http://localhost:5000/api/cursor/mode \
  -H "Content-Type: application/json" \
  -d '{"mode": "line"}'

# Blinking cursor
curl -X PUT http://localhost:5000/api/cursor/mode \
  -H "Content-Type: application/json" \
  -d '{"mode": "blink"}'
```

#### POST /api/cursor/home
Move cursor to home position.

```bash
curl -X POST http://localhost:5000/api/cursor/home
```

### Backlight Control

#### PUT /api/backlight
Set backlight state.

```bash
# Turn on
curl -X PUT http://localhost:5000/api/backlight \
  -H "Content-Type: application/json" \
  -d '{"enabled": true}'

# Turn off
curl -X PUT http://localhost:5000/api/backlight \
  -H "Content-Type: application/json" \
  -d '{"enabled": false}'
```

#### GET /api/backlight
Get backlight state.

```bash
curl http://localhost:5000/api/backlight
```

#### POST /api/backlight/toggle
Toggle backlight on/off.

```bash
curl -X POST http://localhost:5000/api/backlight/toggle
```

### Custom Characters

#### POST /api/custom-chars/{location}
Create custom character at location 0-7 (8-byte bitmap).

```bash
# Create heart character at location 0
curl -X POST http://localhost:5000/api/custom-chars/0 \
  -H "Content-Type: application/json" \
  -d '{"bitmap": [0, 10, 31, 31, 14, 4, 0, 0]}'

# Create smiley at location 1
curl -X POST http://localhost:5000/api/custom-chars/1 \
  -H "Content-Type: application/json" \
  -d '{"bitmap": [0, 10, 10, 0, 17, 14, 0, 0]}'
```

#### GET /api/custom-chars/{location}
Get stored custom character bitmap.

```bash
curl http://localhost:5000/api/custom-chars/0
```

#### POST /api/custom-chars/{location}/display
Display custom character at position.

```bash
curl -X POST http://localhost:5000/api/custom-chars/0/display \
  -H "Content-Type: application/json" \
  -d '{"row": 0, "col": 0}'
```

#### GET /api/custom-chars/presets
List all preset custom characters.

```bash
curl http://localhost:5000/api/custom-chars/presets
```

Available presets: heart, smiley, arrow_up, arrow_down, arrow_left, arrow_right, battery_full, battery_half, battery_empty, bell, check, cross

#### POST /api/custom-chars/preset/{preset_name}
Load preset custom character.

```bash
# Load heart preset to location 0
curl -X POST http://localhost:5000/api/custom-chars/preset/heart \
  -H "Content-Type: application/json" \
  -d '{"location": 0}'

# Load smiley preset to location 1
curl -X POST http://localhost:5000/api/custom-chars/preset/smiley \
  -H "Content-Type: application/json" \
  -d '{"location": 1}'
```

### Animations

#### POST /api/animations/start
Start animation with custom parameters.

```bash
curl -X POST http://localhost:5000/api/animations/start \
  -H "Content-Type: application/json" \
  -d '{"type": "scrolling", "text": "Custom text", "direction": "left", "speed": 0.3, "loop": true}'
```

#### POST /api/animations/stop
Stop current animation.

```bash
curl -X POST http://localhost:5000/api/animations/stop
```

#### GET /api/animations/status
Get current animation status.

```bash
curl http://localhost:5000/api/animations/status
```

#### GET /api/animations/types
List available animation types.

```bash
curl http://localhost:5000/api/animations/types
```

#### POST /api/animations/scrolling
Quick start scrolling text animation.

```bash
# Scroll left (default)
curl -X POST http://localhost:5000/api/animations/scrolling \
  -H "Content-Type: application/json" \
  -d '{"text": "This is scrolling text\!", "direction": "left", "speed": 0.3}'

# Scroll right
curl -X POST http://localhost:5000/api/animations/scrolling \
  -H "Content-Type: application/json" \
  -d '{"text": "Scrolling right", "direction": "right", "speed": 0.2}'

# No loop
curl -X POST http://localhost:5000/api/animations/scrolling \
  -H "Content-Type: application/json" \
  -d '{"text": "One time only", "direction": "left", "speed": 0.3, "loop": false}'
```

#### POST /api/animations/marquee
Quick start continuous marquee animation.

```bash
curl -X POST http://localhost:5000/api/animations/marquee \
  -H "Content-Type: application/json" \
  -d '{"text": "Continuous scrolling message", "speed": 0.2}'
```

#### POST /api/animations/blink
Quick start blinking text animation.

```bash
# Blink 10 times (default)
curl -X POST http://localhost:5000/api/animations/blink \
  -H "Content-Type: application/json" \
  -d '{"text": "ALERT\!", "interval": 0.5, "count": 10}'

# Blink indefinitely
curl -X POST http://localhost:5000/api/animations/blink \
  -H "Content-Type: application/json" \
  -d '{"text": "WARNING", "interval": 0.3, "count": -1}'
```

#### POST /api/animations/reveal
Quick start character reveal (typewriter) animation.

```bash
curl -X POST http://localhost:5000/api/animations/reveal \
  -H "Content-Type: application/json" \
  -d '{"text": "Typewriter effect", "speed": 0.1, "row": 0, "col": 0}'
```

### System

#### GET /api/system/health
Health check endpoint.

```bash
curl http://localhost:5000/api/system/health
```

#### GET /api/system/info
Get system information.

```bash
curl http://localhost:5000/api/system/info
```

#### GET /api/system/i2c-scan
Scan I2C bus for devices.

```bash
curl http://localhost:5000/api/system/i2c-scan
```

#### POST /api/system/reset
Reset LCD to default state.

```bash
curl -X POST http://localhost:5000/api/system/reset
```

## Configuration

### Environment Variables

```bash
FLASK_ENV=production        # Environment: development|production|testing
I2C_ADDRESS=0x3F           # I2C address (hex or decimal)
I2C_BUS=1                  # I2C bus number
LCD_COLS=16                # Display columns
LCD_ROWS=2                 # Display rows
ANIMATION_SPEED=0.3        # Default animation speed (seconds)
LCD_MOCK_MODE=false        # Use mock LCD for testing
FLASK_HOST=0.0.0.0         # Flask server host
FLASK_PORT=5000            # Flask server port
```

### Config File

Edit `config/lcd_config.json`:

```json
{
  "i2c_address": "0x3F",
  "i2c_bus": 1,
  "lcd_cols": 16,
  "lcd_rows": 2,
  "animation_speed": 0.3
}
```

## Example Usage Scenarios

### Display Welcome Message

```bash
# Clear and show centered message
curl -X POST http://localhost:5000/api/display/clear
curl -X POST http://localhost:5000/api/display/line/0 \
  -H "Content-Type: application/json" \
  -d '{"text": "Welcome\!", "align": "center"}'
curl -X POST http://localhost:5000/api/display/line/1 \
  -H "Content-Type: application/json" \
  -d '{"text": "System Ready", "align": "center"}'
```

### Show Temperature with Custom Character

```bash
# Load degree symbol preset
curl -X POST http://localhost:5000/api/custom-chars/preset/arrow_up \
  -H "Content-Type: application/json" \
  -d '{"location": 0}'

# Display temperature
curl -X POST http://localhost:5000/api/display/text \
  -H "Content-Type: application/json" \
  -d '{"text": "Temp: 25", "row": 0, "col": 0}'

curl -X POST http://localhost:5000/api/custom-chars/0/display \
  -H "Content-Type: application/json" \
  -d '{"row": 0, "col": 9}'

curl -X POST http://localhost:5000/api/display/text \
  -H "Content-Type: application/json" \
  -d '{"text": "C", "row": 0, "col": 10}'
```

### Scrolling Notification

```bash
# Long scrolling message
curl -X POST http://localhost:5000/api/animations/marquee \
  -H "Content-Type: application/json" \
  -d '{"text": "System update available - Please restart when convenient", "speed": 0.25}'
```

## Troubleshooting

### I2C Device Not Found

```bash
# Enable I2C on Raspberry Pi
sudo raspi-config
# Navigate to: Interface Options > I2C > Enable

# Scan for devices
i2cdetect -y 1

# Check permissions
ls -l /dev/i2c-1
sudo usermod -aG i2c $USER
```

### Wrong I2C Address

```bash
# Scan to find correct address
i2cdetect -y 1

# Update docker-compose.yml
environment:
  - I2C_ADDRESS=0x27  # Change from 0x3F if needed
```

### Docker Can't Access I2C

```bash
# Ensure user is in i2c group
sudo usermod -aG i2c $USER

# Restart docker service
docker-compose restart
```

### Text Not Displaying

1. Check wiring (SDA, SCL, VCC, GND)
2. Adjust contrast potentiometer on I2C backpack
3. Verify 5V power supply
4. Test backlight: `curl -X PUT http://localhost:5000/api/backlight -H "Content-Type: application/json" -d '{"enabled": true}'`

### Animation Won't Stop

```bash
# Force stop
curl -X POST http://localhost:5000/api/animations/stop

# Reset LCD
curl -X POST http://localhost:5000/api/system/reset
```

## Development

### Run in Development Mode

```bash
FLASK_ENV=development LCD_MOCK_MODE=true python run.py
```

### Run Tests

```bash
pytest tests/
```

### Project Structure

```
lcd-api/
├── app/                    # Application code
│   ├── __init__.py        # Flask app factory
│   ├── config.py          # Configuration
│   ├── lcd_controller.py  # LCD hardware abstraction
│   ├── animations.py      # Animation engine
│   ├── utils.py           # Utilities and validators
│   └── routes/            # API blueprints
├── docker/                # Docker files
├── config/                # Configuration files
├── requirements.txt       # Python dependencies
├── run.py                 # Entry point
└── README.md             # This file
```

## API Response Format

All endpoints return JSON responses:

**Success:**
```json
{
  "success": true,
  "message": "Operation completed"
}
```

**Error:**
```json
{
  "success": false,
  "error": "Error description"
}
```

## License

MIT License - Free to use and modify

## Support

For issues or questions, please open an issue on the project repository.

## System Stats Display Service

The project includes a Python script that displays real-time Raspberry Pi system statistics on the LCD.

### Features

- **Real-time monitoring**: CPU usage, temperature, RAM usage, and disk usage
- **Auto-scrolling**: Long stats automatically scroll on line 1
- **Systemd integration**: Runs as a service with auto-start on boot
- **Clean shutdown**: Automatically clears the display when service stops
- **Updates every 5 seconds**: Configurable refresh interval

### Manual Usage

Run the stats display manually:

```bash
cd ~/lcd-api
python3 system_stats_display.py
```

Press Ctrl+C to stop. The display will automatically clear when stopped.

### Systemd Service Setup

Install as a systemd service for automatic startup on boot:

```bash
cd ~/lcd-api
./setup_systemd_service.sh
```

### Service Management

```bash
# Check service status
sudo systemctl status lcd-system-stats

# Start the service
sudo systemctl start lcd-system-stats

# Stop the service (will clear the display)
sudo systemctl stop lcd-system-stats

# Restart the service
sudo systemctl restart lcd-system-stats

# Enable auto-start on boot
sudo systemctl enable lcd-system-stats

# Disable auto-start on boot
sudo systemctl disable lcd-system-stats

# View live logs
journalctl -u lcd-system-stats -f
```

### What's Displayed

The stats scroll on **line 1** (bottom line) in the format:
```
CPU:15.5% Temp:56.2°C RAM:76.0% Disk:80% |
```

**Note:** Line 0 (top line) remains available for other messages via the API.

### Configuration

Edit `system_stats_display.py` to customize:

```python
UPDATE_INTERVAL = 5    # Seconds between updates
LINE_NUM = 1           # Display line (0 or 1)
SCROLL_SPEED = 0.3     # Scroll speed in seconds
SCROLL_LOOP = True     # Continuous loop
```

