#!/bin/sh

echo "LCD API Starting..."

# Check I2C device exists
if [ ! -e /dev/i2c-1 ]; then
    echo "WARNING: /dev/i2c-1 not found. Running in mock mode."
    export LCD_MOCK_MODE=true
else
    echo "I2C device found at /dev/i2c-1"
    
    # Scan I2C bus if not in mock mode
    if [ "$LCD_MOCK_MODE" != "true" ]; then
        echo "Scanning I2C bus..."
        i2cdetect -y 1 || echo "I2C scan failed (this is normal if permission denied)"
    fi
fi

echo "Starting application..."

# Execute main command
exec "$@"
