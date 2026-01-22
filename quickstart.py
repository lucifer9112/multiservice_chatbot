#!/usr/bin/env python3
"""
Quick Start Script for FastSewa Chatbot
Validates setup and runs diagnostics
"""

import os
import sys
from pathlib import Path


def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required. You have {version.major}.{version.minor}")
        return False
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True


def check_files():
    """Check if all required files exist"""
    required_files = [
        "smart_chat.py",
        "pdf_generator.py",
        "config.py",
        "logger.py",
        "intents.json",
        "invoice_template.html",
        "requirements.txt",
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} (MISSING)")
            all_exist = False
    
    return all_exist


def check_directories():
    """Check if required directories can be created"""
    dirs = ["logs", "generated_pdfs"]
    for dir_name in dirs:
        try:
            Path(dir_name).mkdir(exist_ok=True)
            print(f"✅ Directory {dir_name}/ ready")
        except Exception as e:
            print(f"❌ Cannot create {dir_name}/: {e}")
            return False
    return True


def check_dependencies():
    """Check if Python dependencies are installed"""
    dependencies = ["pdfkit", "jinja2"]
    missing = []
    
    for dep in dependencies:
        try:
            __import__(dep)
            print(f"✅ {dep}")
        except ImportError:
            print(f"❌ {dep} (MISSING)")
            missing.append(dep)
    
    if missing:
        print(f"\n⚠️  Install missing dependencies:")
        print(f"   pip install -r requirements.txt")
        return False
    
    return True


def check_wkhtmltopdf():
    """Check if wkhtmltopdf is available"""
    try:
        from config import WKHTMLTOPDF_CMD
        if os.path.exists(WKHTMLTOPDF_CMD):
            print(f"✅ wkhtmltopdf found at {WKHTMLTOPDF_CMD}")
            return True
        else:
            print(f"❌ wkhtmltopdf not found at {WKHTMLTOPDF_CMD}")
            print("   Install from: https://wkhtmltopdf.org/download.html")
            print(f"   Or set WKHTMLTOPDF_PATH environment variable")
            return False
    except Exception as e:
        print(f"⚠️  Could not check wkhtmltopdf: {e}")
        return False


def main():
    """Run all checks"""
    print("\n" + "=" * 60)
    print("FastSewa Chatbot - Quick Start Validation")
    print("=" * 60 + "\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Required Files", check_files),
        ("Directories", check_directories),
        ("Python Dependencies", check_dependencies),
        ("wkhtmltopdf", check_wkhtmltopdf),
    ]
    
    results = []
    for check_name, check_func in checks:
        print(f"\n{check_name}:")
        print("-" * 40)
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"❌ Error during check: {e}")
            results.append((check_name, False))
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("-" * 60)
    
    all_passed = True
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {check_name}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! You're ready to go.\n")
        print("To start the chatbot:")
        print("   python smart_chat.py\n")
        return 0
    else:
        print("\n⚠️  Some checks failed. Fix the issues above and try again.\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
