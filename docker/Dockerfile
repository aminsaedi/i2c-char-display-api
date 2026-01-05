FROM python:3.11-alpine

# Install I2C tools and build dependencies
RUN apk add --no-cache     i2c-tools     gcc     musl-dev     linux-headers     wget

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/
COPY run.py .
COPY config/ ./config/

# Create non-root user
RUN adduser -D -u 1000 flaskuser &&     chown -R flaskuser:flaskuser /app

USER flaskuser

# Expose Flask port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s     CMD wget --no-verbose --tries=1 --spider http://localhost:5000/health || exit 1

# Entry point
ENTRYPOINT ["/app/docker/entrypoint.sh"]
CMD ["python", "run.py"]
