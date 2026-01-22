# FastSewa Smart Chat Assistant

A production-ready conversational chatbot system for FastSewa Facilities service inquiries.

## Features

- **Multi-service Support**: Construction, Security, Medical, Finance, Materials, Legal, Repair, and Land Verification
- **Context-aware Conversations**: Stateful dialog management for natural interactions
- **PDF Invoice Generation**: Automatic generation of service inquiry invoices
- **Error Handling**: Robust error handling with detailed logging
- **Input Validation**: Comprehensive validation for all user inputs
- **Configuration Management**: Centralized configuration for easy deployment

## Architecture

```
smart_chat.py       - Main chatbot logic with conversation flows
pdf_generator.py    - PDF invoice generation module
config.py          - Centralized configuration
logger.py          - Logging setup
intents.json       - Service patterns and responses
invoice_template.html - PDF template
```

## Setup & Installation

### Prerequisites

- Python 3.8+
- wkhtmltopdf (for PDF generation)

### Install wkhtmltopdf

**Windows:**
```bash
# Using Chocolatey
choco install wkhtmltopdf

# Or download from: https://wkhtmltopdf.org/download.html
```

**Linux:**
```bash
sudo apt-get install wkhtmltopdf
```

### Python Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### Environment Variables

Set these before running:

```bash
# Optional: Path to wkhtmltopdf
set WKHTMLTOPDF_PATH=C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe

# Optional: Debug mode
set DEBUG=False

# Optional: Log level
set LOG_LEVEL=INFO
```

### Configuration File

Edit [config.py](config.py) to customize:
- Service labels and definitions
- PDF options and output directory
- Email addresses for contact
- Input validation limits
- EMI calculation percentage

## Running the Application

### Interactive Mode

```bash
python smart_chat.py
```

### Programmatic Usage

```python
from smart_chat import get_response

response = get_response("I need construction services", user_id="user123")
print(response)
```

## Service Flows

### Construction (FS_BUILD)
1. User requests construction service
2. Provide plot size
3. Provide location
4. PDF invoice generated

### Security (FS_SECURE)
1. User requests security
2. Specify property type (residential/commercial)
3. Number of guards needed
4. Service location
5. PDF invoice generated

### Medical (FS_MEDICAL)
1. User describes symptoms
2. Provide location
3. PDF request generated

### Finance (FS_FINANCE)
1. Monthly income
2. Monthly expenses
3. Finance goal
4. PDF recommendation generated with safe EMI calculations

### Material Suppliers (FS_MATERIAL)
1. Material type
2. Supplier category
3. Quantity needed
4. Delivery location
5. PDF inquiry generated

### Other Services
- Legal & GST: Email-based inquiry
- Land Verification: Email-based verification request
- Repair & Maintenance: Email-based service request

## Bugs Fixed

1. **Missing Input Validation**: Added comprehensive validation for phone numbers, numeric inputs, and location names
2. **Uninitialized User Data**: Fixed safe access to user_data with fallbacks to "Guest User" and "N/A"
3. **Missing Error Handling**: Added try-catch blocks with detailed error logging in PDF generation
4. **Missing Dependency Checks**: Added wkhtmltopdf and template file verification before PDF generation
5. **No Logging**: Implemented comprehensive logging to file and console
6. **Hardcoded Paths**: Moved to centralized config.py with environment variable support
7. **Poor Type Validation**: Added proper integer conversion with range checks for financial calculations
8. **Missing Configuration**: Created config.py for production-ready settings
9. **Unhandled Edge Cases**: Added boundary checks for negative values, empty inputs, and long strings

## Production Checklist

- ✅ Centralized configuration
- ✅ Comprehensive error handling
- ✅ Input validation and sanitization
- ✅ Logging with file rotation support
- ✅ Dependency verification
- ✅ Safe null/None handling
- ✅ Type safety and conversion
- ✅ Session management
- ✅ Documentation and docstrings
- ✅ PDF error handling with recovery
- ✅ Environment variable support

## Logging

Logs are written to `logs/fastsewa.log` with INFO level by default.

To change log level:
```bash
set LOG_LEVEL=DEBUG
```

## Troubleshooting

### PDF Generation Fails
```
Error: wkhtmltopdf executable not found
```
**Solution**: Install wkhtmltopdf or set WKHTMLTOPDF_PATH environment variable

### Template Not Found
```
Error: Invoice template not found
```
**Solution**: Ensure `invoice_template.html` exists in the project root

### JSON Load Error
```
Error: Invalid JSON in intents file
```
**Solution**: Verify `intents.json` has valid JSON syntax

## Production Deployment

1. Copy all files to production server
2. Set environment variables
3. Install Python dependencies: `pip install -r requirements.txt`
4. Create `logs/` directory with write permissions
5. Test PDF generation: `python pdf_test.py`
6. Start the chatbot: `python smart_chat.py`

## API Example

```python
from smart_chat import get_response

# Start conversation
response = get_response("Hello", user_id="user_123")
# Output: Welcome to FastSewa...

# Continue conversation
response = get_response("construction", user_id="user_123")
# Output: What is the plot size?

response = get_response("2000", user_id="user_123")
# Output: Got it! Plot size: 2000 sqft. Which city?

response = get_response("Mumbai", user_id="user_123")
# Output: PDF generated. Our team will contact you...
```

## Support

For issues or questions, contact: admin@fastsewa.com

## Version

FastSewa Smart Chat Assistant v1.0
