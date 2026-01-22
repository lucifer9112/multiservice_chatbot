"""
PDF Invoice Generator for FastSewa Services
Generates professional service enquiry PDFs using Jinja2 templates
"""

import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

try:
    import pdfkit
    from jinja2 import Environment, FileSystemLoader, TemplateNotFound
except ImportError as e:
    raise ImportError(f"Required dependencies missing: {e}. Install with: pip install pdfkit jinja2") from e

from config import (
    WKHTMLTOPDF_CMD,
    PDF_OPTIONS,
    OUTPUT_DIR,
    INVOICE_TEMPLATE_FILE,
    SERVICE_LABELS,
)
from logger import get_logger

logger = get_logger(__name__)


def check_wkhtmltopdf():
    """Verify wkhtmltopdf is installed and accessible"""
    if not os.path.exists(WKHTMLTOPDF_CMD):
        logger.error(f"wkhtmltopdf not found at: {WKHTMLTOPDF_CMD}")
        raise FileNotFoundError(
            f"wkhtmltopdf executable not found at {WKHTMLTOPDF_CMD}. "
            "Please install wkhtmltopdf from https://wkhtmltopdf.org/download.html or set WKHTMLTOPDF_PATH environment variable."
        )
    logger.debug(f"wkhtmltopdf found at: {WKHTMLTOPDF_CMD}")


def check_template_file():
    """Verify template file exists"""
    if not os.path.exists(INVOICE_TEMPLATE_FILE):
        logger.error(f"Template file not found: {INVOICE_TEMPLATE_FILE}")
        raise FileNotFoundError(
            f"Invoice template not found at {INVOICE_TEMPLATE_FILE}"
        )
    logger.debug(f"Template file found: {INVOICE_TEMPLATE_FILE}")


def generate_invoice(customer_info, enquiry_info):
    """
    Generate PDF invoice for service enquiry
    
    Args:
        customer_info (dict): Customer details with keys: full_name, phone, address
        enquiry_info (dict): Enquiry details with keys: id, service_type, form_data
        
    Returns:
        str: Success message with file path
        
    Raises:
        ValueError: If required fields are missing
        FileNotFoundError: If template or wkhtmltopdf not found
        Exception: If PDF generation fails
    """
    try:
        # Validate inputs
        if not isinstance(customer_info, dict) or not isinstance(enquiry_info, dict):
            raise ValueError("customer_info and enquiry_info must be dictionaries")
        
        required_customer_fields = ["full_name", "phone", "address"]
        required_enquiry_fields = ["id", "service_type", "form_data"]
        
        for field in required_customer_fields:
            if field not in customer_info:
                raise ValueError(f"Missing required field in customer_info: {field}")
        
        for field in required_enquiry_fields:
            if field not in enquiry_info:
                raise ValueError(f"Missing required field in enquiry_info: {field}")
        
        # Check dependencies
        check_wkhtmltopdf()
        check_template_file()
        
        # Ensure output directory exists
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        
        # Load template
        try:
            template_dir = INVOICE_TEMPLATE_FILE.parent
            env = Environment(
                loader=FileSystemLoader(str(template_dir)),
                autoescape=True,
                trim_blocks=True,
                lstrip_blocks=True
            )
            template = env.get_template(INVOICE_TEMPLATE_FILE.name)
        except TemplateNotFound as e:
            logger.error(f"Template file not found: {e}")
            raise FileNotFoundError(f"Invoice template not found: {INVOICE_TEMPLATE_FILE}") from e
        
        # Prepare context
        service_type = enquiry_info.get("service_type", "FS_OTHER")
        service_label = SERVICE_LABELS.get(service_type, "FastSewa Facilities Service")
        
        context = {
            "customer": customer_info,
            "enquiry": enquiry_info,
            "service_label": service_label,
            "generated_at": datetime.now().strftime("%d %b %Y, %I:%M %p")
        }
        
        # Render HTML
        html_content = template.render(context)
        
        # Generate PDF filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"FastSewa_{service_type}_{timestamp}.pdf"
        output_path = OUTPUT_DIR / file_name
        
        # Create PDF
        try:
            config = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_CMD)
            pdfkit.from_string(
                html_content,
                str(output_path),
                options=PDF_OPTIONS,
                configuration=config
            )
        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            raise RuntimeError(f"Failed to generate PDF: {e}") from e
        
        logger.info(f"PDF generated successfully: {output_path}")
        return f"📄 PDF generated successfully: {output_path}"
        
    except Exception as e:
        logger.error(f"Error in generate_invoice: {e}", exc_info=True)
        raise
