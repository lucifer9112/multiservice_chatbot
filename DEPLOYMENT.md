# FastSewa Chatbot - Deployment Guide

## Pre-Deployment Checklist

### 1. System Requirements
- Python 3.8 or higher
- 200MB disk space minimum
- Windows/Linux/macOS
- wkhtmltopdf 0.12.5 or higher

### 2. Installation Steps

```bash
# Clone or download the project
cd /path/to/fastsewa

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install wkhtmltopdf
# Windows: Download from https://wkhtmltopdf.org/download.html
# Linux: sudo apt-get install wkhtmltopdf
# Mac: brew install wkhtmltopdf
```

### 3. Configuration

#### Environment Variables

Create a `.env` file or set system variables:

```bash
# Production settings
DEBUG=False
LOG_LEVEL=INFO
WKHTMLTOPDF_PATH=/path/to/wkhtmltopdf

# For Windows default installation:
WKHTMLTOPDF_PATH=C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe
```

#### Config File Updates

Edit `config.py` if needed:
- Modify `ADMIN_EMAIL` for your support email
- Adjust `MAX_USER_INPUT_LENGTH` if needed
- Update PDF margins and formatting

### 4. Testing

```bash
# Test PDF generation with all services
python pdf_test.py

# Expected output:
# ✅ FS_BUILD: 📄 PDF generated successfully: ...
# ✅ FS_SECURE: 📄 PDF generated successfully: ...
# ...

# Test chatbot interactively
python smart_chat.py

# Try some commands:
# > Hi
# > Construction
# > 2000
# > Mumbai
```

### 5. Directory Structure

Ensure these directories exist (they'll be created automatically):

```
project/
├── generated_pdfs/          # Created automatically
├── logs/                    # Created automatically
├── config.py
├── logger.py
├── smart_chat.py
├── pdf_generator.py
├── intents.json
├── invoice_template.html
├── pdf_test.py
└── requirements.txt
```

### 6. Running in Production

#### Option A: Interactive Terminal
```bash
python smart_chat.py
```

#### Option B: As a Service (Windows)
```bash
# Create a batch script (start_chatbot.bat)
@echo off
cd /d C:\path\to\fastsewa
python smart_chat.py
pause
```

#### Option C: Background Service (Linux)
```bash
# Create systemd service
sudo nano /etc/systemd/system/fastsewa.service

[Unit]
Description=FastSewa Chatbot
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/fastsewa
ExecStart=/opt/fastsewa/venv/bin/python smart_chat.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target

# Enable and start
sudo systemctl enable fastsewa
sudo systemctl start fastsewa
sudo systemctl status fastsewa
```

#### Option D: Docker Deployment
```dockerfile
FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    wkhtmltopdf \
    xvfb \
    fontconfig \
    freetype2-demos

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

CMD ["python", "smart_chat.py"]
```

### 7. Monitoring & Logging

Monitor the logs directory:
```bash
# Windows
type logs\fastsewa.log
tail -f logs\fastsewa.log

# Linux/Mac
tail -f logs/fastsewa.log
```

Monitor PDF generation:
```bash
ls -lh generated_pdfs/    # Linux/Mac
dir generated_pdfs\       # Windows
```

### 8. Troubleshooting

#### Issue: wkhtmltopdf not found
```bash
# Solution 1: Install it
# Windows: Download and run installer
# Linux: sudo apt-get install wkhtmltopdf

# Solution 2: Set environment variable
export WKHTMLTOPDF_PATH=/usr/local/bin/wkhtmltopdf

# Verify installation
wkhtmltopdf --version
```

#### Issue: Permission denied on logs directory
```bash
# Solution: Create logs directory with proper permissions
mkdir -p logs
chmod 755 logs
```

#### Issue: Template file not found
```bash
# Ensure invoice_template.html is in project root
ls invoice_template.html  # or 'dir' on Windows

# If missing, restore from backup or regenerate
```

#### Issue: PDF generation is slow
- This is normal for the first run (wkhtmltopdf initialization)
- Subsequent PDFs generate faster
- For high volume, consider a queue system

### 9. Security Considerations

1. **Input Validation**: Already implemented with max length checks
2. **File Permissions**: Restrict access to generated_pdfs and logs
3. **Logging**: Logs contain user data - protect log files
4. **Email Configuration**: Don't hardcode sensitive email credentials
5. **Database**: For production scale, consider adding a database backend

### 10. Performance Optimization

For high volume deployments:

```python
# Consider adding caching for intents
from functools import lru_cache

@lru_cache(maxsize=128)
def get_cached_intents():
    return json.load(open("intents.json"))

# Consider implementing queue for PDFs
from queue import Queue
pdf_queue = Queue()
```

### 11. Backup Strategy

```bash
# Daily backup script
#!/bin/bash
BACKUP_DIR="backups/$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR
cp -r generated_pdfs/* $BACKUP_DIR/
cp logs/fastsewa.log $BACKUP_DIR/
```

### 12. Maintenance

**Weekly:**
- Check log file size
- Verify PDF generation success rate
- Monitor disk space

**Monthly:**
- Archive old PDFs
- Rotate logs
- Update intents.json if needed
- Test disaster recovery

**Quarterly:**
- Security audit
- Performance review
- Update dependencies: `pip list --outdated`

## API Integration Example

To integrate with a web application:

```python
from smart_chat import get_response
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message')
    user_id = data.get('user_id', 'web_user')
    
    try:
        response = get_response(user_message, user_id)
        return jsonify({'status': 'success', 'message': response})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
```

## Support & Contact

For deployment issues: admin@fastsewa.com

## Version History

- **v1.0** - Initial production-ready release
  - Fixed all identified bugs
  - Added comprehensive logging
  - Centralized configuration
  - Production error handling
