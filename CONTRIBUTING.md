# Contributing to LCD 1602 I2C REST API

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/lcd-api.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes thoroughly
6. Commit with descriptive messages
7. Push to your fork
8. Create a Pull Request

## Development Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/lcd-api.git
cd lcd-api

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run in development mode
FLASK_ENV=development python run.py
```

## Testing

Before submitting a PR:

1. Test all API endpoints
2. Verify Docker build works: `docker-compose build`
3. Test with real hardware if possible
4. Update documentation if adding features

## Code Style

- Follow PEP 8 guidelines for Python code
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and single-purpose

## Pull Request Guidelines

- Provide a clear description of the changes
- Reference any related issues
- Include examples/tests for new features
- Update README.md if adding new functionality
- Keep commits atomic and well-described

## Reporting Issues

When reporting issues, include:

- LCD model and I2C address
- Raspberry Pi model and OS version
- Error messages and logs
- Steps to reproduce
- Expected vs actual behavior

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
