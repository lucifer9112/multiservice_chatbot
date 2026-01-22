"""
Production configuration for FastSewa Chatbot System
"""

import os
from pathlib import Path

# Environment
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# File paths
BASE_DIR = Path(__file__).parent
INTENTS_FILE = BASE_DIR / "intents.json"
INVOICE_TEMPLATE_FILE = BASE_DIR / "invoice_template.html"
OUTPUT_DIR = BASE_DIR / "generated_pdfs"

# PDF Configuration
WKHTMLTOPDF_CMD = os.getenv(
    "WKHTMLTOPDF_PATH",
    r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
)

PDF_OPTIONS = {
    "page-size": "A4",
    "encoding": "UTF-8",
    "margin-top": "10mm",
    "margin-bottom": "10mm",
    "margin-left": "8mm",
    "margin-right": "8mm"
}

# Contact
ADMIN_EMAIL = "admin@fastsewa.com"
SUPPORT_EMAIL = "support@fastsewa.com"

# Constants
MIN_LOCATION_LENGTH = 3
MAX_USER_INPUT_LENGTH = 500
SESSION_TIMEOUT_MINUTES = 30

# Service Labels
SERVICE_LABELS = {
    "FS_MEDICAL": "Medical Services",
    "FS_LAND": "Land Verification",
    "FS_REPAIR": "Repair & Maintenance",
    "FS_FINANCE": "Finance Assistant",
    "FS_MATERIAL": "Material Suppliers",
    "FS_LEGAL": "Legal & GST Services",
    "FS_OTHER": "Other Services",
    "FS_BUILD": "Construction (BuildNet)",
    "FS_SECURE": "Security Guards (SecureForce)"
}

SERVICES = {
    "FS_BUILD": "Construction (BuildNet)",
    "FS_SECURE": "Security Guards (SecureForce)",
    "FS_LEGAL": "Legal & GST (Filings)",
    "FS_MEDICAL": "Medical Services",
    "FS_LAND": "Land Verification",
    "FS_REPAIR": "Repair & Maintenance",
    "FS_FINANCE": "Finance Assistant",
    "FS_MATERIAL": "Material Suppliers",
    "FS_OTHER": "Other Services",
}

# EMI calculation
EMI_SAFE_PERCENTAGE = 0.4  # 40% of income

# Validation
VALID_PROPERTY_TYPES = {"residential", "commercial", "industrial", "mixed"}
