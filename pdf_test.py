"""
Test script for PDF generation
Tests all service types to ensure PDF generation works correctly
"""

import sys
import traceback

import pdf_generator
from config import SERVICE_LABELS


def test_service(service_type):
    """Test PDF generation for a specific service"""
    try:
        customer_info = {
            "full_name": "Test User",
            "phone": "9999999999",
            "address": "Test City"
        }

        enquiry_info = {
            "id": 1234,
            "service_type": service_type,
            "form_data": {
                "requirements": f"Sample requirements for {service_type}",
                "budget_range": "As per discussion"
            }
        }

        result = pdf_generator.generate_invoice(customer_info, enquiry_info)
        print(f"✅ {service_type}: {result}")
        return True
    except Exception as e:
        print(f"❌ {service_type}: {str(e)}")
        traceback.print_exc()
        return False


def main():
    """Run all service tests"""
    print("\n" + "=" * 60)
    print("FastSewa PDF Generation Test Suite")
    print("=" * 60 + "\n")

    services = list(SERVICE_LABELS.keys())
    passed = 0
    failed = 0

    for service in services:
        print(f"Testing {service}...")
        if test_service(service):
            passed += 1
        else:
            failed += 1
        print()

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60 + "\n")

    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

