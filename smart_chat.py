"""
FastSewa Smart Chat Assistant
Context-aware conversational chatbot for service enquiries
"""

import json
import random
from datetime import datetime
from pathlib import Path

import pdf_generator
from config import (
    INTENTS_FILE,
    ADMIN_EMAIL,
    MIN_LOCATION_LENGTH,
    MAX_USER_INPUT_LENGTH,
    SERVICES,
    EMI_SAFE_PERCENTAGE,
)
from logger import get_logger

logger = get_logger(__name__)

# =============================================
# CONFIGURATION & DATA LOADING
# =============================================

try:
    with open(INTENTS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)
    logger.info("✅ FastSewa Chatbot System Loaded")
except FileNotFoundError:
    logger.error(f"Intents file not found: {INTENTS_FILE}")
    raise
except json.JSONDecodeError as e:
    logger.error(f"Invalid JSON in intents file: {e}")
    raise

# =============================================
# MEMORY STORAGE
# =============================================
user_context = {}  # Tracks conversation flow state
user_data = {}  # Stores collected information
active_service = {}  # Explicitly tracks which service user selected

# =============================================
# HELPER FUNCTIONS
# =============================================


def reset_user_session(user_id: str) -> None:
    """Reset user session data"""
    user_context[user_id] = None
    user_data[user_id] = {}
    active_service[user_id] = None
    logger.debug(f"Session reset for user: {user_id}")


def validate_input(input_text: str, expected_type: str = "text"):
    """
    Validate user input based on expected type
    
    Args:
        input_text: Raw user input
        expected_type: Type of validation (text, number, location, phone)
        
    Returns:
        tuple: (is_valid, result) - Boolean and processed result or error message
    """
    input_text = input_text.strip()
    
    if not input_text:
        return False, "Please provide valid input."
    
    if len(input_text) > MAX_USER_INPUT_LENGTH:
        return False, f"Input too long. Maximum {MAX_USER_INPUT_LENGTH} characters allowed."
    
    if expected_type == "number":
        numbers = "".join(filter(str.isdigit, input_text))
        if not numbers:
            return False, "Please provide a valid number (e.g., 1500 sqft)."
        try:
            return True, str(int(numbers))  # Validate it's a valid integer
        except ValueError:
            return False, "Please provide a valid number."
    
    if expected_type == "location":
        if len(input_text) < MIN_LOCATION_LENGTH:
            return False, f"Please provide a valid city/area name (at least {MIN_LOCATION_LENGTH} characters)."
        return True, input_text.title()
    
    if expected_type == "phone":
        numbers = "".join(filter(str.isdigit, input_text))
        if len(numbers) < 10:
            return False, "Please provide a valid phone number (at least 10 digits)."
        return True, numbers[-10:]  # Take last 10 digits
    
    return True, input_text


def get_safe_user_data(user_id: str, key: str, default=None):
    """Safely get user data with default fallback"""
    return user_data.get(user_id, {}).get(key, default)


# =============================================
# CORE CHATBOT LOGIC
# =============================================


def get_response(user_input: str, user_id: str = "default") -> str:
    """
    Generate chatbot response based on user input
    
    Args:
        user_input: User's message
        user_id: Unique identifier for user session
        
    Returns:
        str: Chatbot response
    """
    user_input_lower = user_input.lower()
    current_context = user_context.get(user_id)
    current_service = active_service.get(user_id)
    
    if user_id not in user_data:
        user_data[user_id] = {}
    
    logger.debug(f"User {user_id}: {user_input[:50]}... | Service: {current_service} | Context: {current_context}")
    
    # Special command: reset session
    if user_input_lower in ["reset", "start over"]:
        reset_user_session(user_id)
        return (
            "Session reset. Type 'hi' or 'hello' to start fresh with FastSewa services!"
        )
    
    # Special command: show profile
    if user_input_lower in ["my profile", "show profile"]:
        profile = get_safe_user_data(user_id, "profile", {})
        if profile:
            return f"Your profile:\n{json.dumps(profile, indent=2)}"
        return "No profile data collected yet."
    
    # ========== SERVICE-SPECIFIC FLOWS ==========
    
    # CONSTRUCTION (FS_BUILD)
    if current_service == "FS_BUILD":
        if current_context == "waiting_for_plotsize":
            is_valid, result = validate_input(user_input, "number")
            if not is_valid:
                return f"❌ {result} Please try again (e.g., 1500 sqft)."
            
            user_data[user_id]["plot_size"] = result
            user_context[user_id] = "waiting_for_location"
            return (
                f"✅ Got it! Plot size: {result} sqft.\n"
                "Now, which city/area is this project in?"
            )
        
        if current_context == "waiting_for_location":
            is_valid, result = validate_input(user_input, "location")
            if not is_valid:
                return f"❌ {result}"
            
            user_data[user_id]["location"] = result
            try:
                customer_info = {
                    "full_name": get_safe_user_data(user_id, "name", "Guest User"),
                    "phone": get_safe_user_data(user_id, "phone", "N/A"),
                    "address": result,
                }
                
                enquiry_info = {
                    "id": random.randint(1000, 9999),
                    "service_type": "FS_BUILD",
                    "form_data": {
                        "requirements": (
                            "Construction Project - "
                            f"{user_data[user_id]['plot_size']} sqft in {result}"
                        ),
                        "budget_range": "As per estimate",
                        "plot_area": user_data[user_id]["plot_size"],
                    },
                }
                
                pdf_result = pdf_generator.generate_invoice(customer_info, enquiry_info)
                reset_user_session(user_id)
                
                return (
                    "🎉 Perfect! Your Construction quote is ready.\n\n"
                    f"{pdf_result}\n\n"
                    "Our team will contact you within 24 hours. "
                    "Thank you for choosing FastSewa! 🙌"
                )
            except Exception as e:
                logger.error(f"Error in FS_BUILD flow: {e}", exc_info=True)
                reset_user_session(user_id)
                return (
                    f"⚠️ Error generating PDF: {str(e)}.\n"
                    f"Please try again or contact {ADMIN_EMAIL}. We appreciate your patience."
                )
    
    # SECURITY (FS_SECURE)
    if current_service == "FS_SECURE":
        if current_context == "waiting_for_property_type":
            property_type = user_input.title()
            user_data[user_id]["property_type"] = property_type
            user_context[user_id] = "waiting_for_guard_count"
            return (
                f"✅ {property_type} security noted. Great choice for safety! 🛡️\n"
                "How many guards do you need? (e.g., 1, 2, 3)"
            )
        
        if current_context == "waiting_for_guard_count":
            is_valid, result = validate_input(user_input, "number")
            if not is_valid:
                return f"❌ {result}"
            
            user_data[user_id]["guard_count"] = result
            user_context[user_id] = "waiting_for_security_location"
            return (
                f"✅ {result} guard(s) requested.\n"
                "Please share the city/area where security is required."
            )
        
        if current_context == "waiting_for_security_location":
            is_valid, result = validate_input(user_input, "location")
            if not is_valid:
                return f"❌ {result}"
            
            try:
                customer_info = {
                    "full_name": get_safe_user_data(user_id, "name", "Guest User"),
                    "phone": get_safe_user_data(user_id, "phone", "N/A"),
                    "address": result,
                }
                
                enquiry_info = {
                    "id": random.randint(1000, 9999),
                    "service_type": "FS_SECURE",
                    "form_data": {
                        "requirements": (
                            f"{user_data[user_id]['guard_count']} guards for "
                            f"{user_data[user_id]['property_type']} in {result}"
                        ),
                        "budget_range": "As per contract",
                    },
                }
                
                pdf_result = pdf_generator.generate_invoice(customer_info, enquiry_info)
                reset_user_session(user_id)
                
                return (
                    "🎉 Security request captured successfully!\n\n"
                    f"{pdf_result}\n\n"
                    "Our SecureForce team will reach out soon. "
                    "Thank you for trusting us with your safety. 🙏"
                )
            except Exception as e:
                logger.error(f"Error in FS_SECURE flow: {e}", exc_info=True)
                reset_user_session(user_id)
                return (
                    f"⚠️ Error: {str(e)}.\n"
                    "Please try again. We appreciate your patience."
                )
    
    # MEDICAL (FS_MEDICAL)
    if current_service == "FS_MEDICAL":
        if current_context == "waiting_for_symptoms":
            symptoms = user_input.strip()
            user_data[user_id]["symptoms"] = symptoms
            user_context[user_id] = "waiting_for_medical_location"
            return (
                f"✅ Noted: {symptoms}.\n"
                "Which location do you need the medical service in? 🏥"
            )
        
        if current_context == "waiting_for_medical_location":
            is_valid, result = validate_input(user_input, "location")
            if not is_valid:
                return f"❌ {result}"
            
            try:
                customer_info = {
                    "full_name": get_safe_user_data(user_id, "name", "Guest User"),
                    "phone": get_safe_user_data(user_id, "phone", "N/A"),
                    "address": result,
                }
                
                enquiry_info = {
                    "id": random.randint(1000, 9999),
                    "service_type": "FS_MEDICAL",
                    "form_data": {
                        "requirements": (
                            "Medical assistance for: "
                            f"{user_data[user_id]['symptoms']}"
                        ),
                        "budget_range": "Consultation fee applies",
                    },
                }
                
                pdf_result = pdf_generator.generate_invoice(customer_info, enquiry_info)
                reset_user_session(user_id)
                
                return (
                    "🎉 Medical service request created successfully!\n\n"
                    f"{pdf_result}\n\n"
                    "Our doctor will contact you shortly. "
                    "Thank you for trusting FastSewa with your health. ❤️"
                )
            except Exception as e:
                logger.error(f"Error in FS_MEDICAL flow: {e}", exc_info=True)
                reset_user_session(user_id)
                return (
                    f"⚠️ Error: {str(e)}.\n"
                    "If this is an emergency please contact local emergency numbers. "
                    "We appreciate your understanding."
                )
    
    # FINANCE (FS_FINANCE)
    if current_service == "FS_FINANCE":
        if current_context == "waiting_for_finance_income":
            is_valid, result = validate_input(user_input, "number")
            if not is_valid:
                return (
                    f"❌ {result} Please enter a valid monthly income in rupees."
                )
            
            try:
                income = int(result)
                if income < 0:
                    return "❌ Please enter a positive income value."
                user_data[user_id]["monthly_income"] = income
            except ValueError:
                return "❌ Please enter a valid number."
            
            user_context[user_id] = "waiting_for_finance_expense"
            return (
                f"✅ Noted monthly income: ₹{income:,}.\n"
                "Now, approximately how much are your monthly expenses? "
                "(Example: 22000)"
            )
        
        if current_context == "waiting_for_finance_expense":
            is_valid, result = validate_input(user_input, "number")
            if not is_valid:
                return (
                    f"❌ {result} Please enter a valid monthly expense amount."
                )
            
            try:
                income = get_safe_user_data(user_id, "monthly_income", 0)
                expense = int(result)
                
                if expense < 0:
                    return "❌ Please enter a positive expense value."
                
                savings = max(income - expense, 0)
                
                user_data[user_id]["monthly_expense"] = expense
                user_data[user_id]["estimated_savings"] = savings
            except ValueError:
                return "❌ Please enter a valid number."
            
            user_context[user_id] = "waiting_for_finance_goal"
            
            return (
                f"✅ Monthly expenses noted: ₹{expense:,}.\n"
                f"Estimated savings per month: ~₹{savings:,}.\n\n"
                "What is your primary finance goal right now?\n"
                "Options: control spending / close loan / build emergency fund / "
                "invest / tax planning / home loan / personal loan"
            )
        
        if current_context == "waiting_for_finance_goal":
            goal = user_input.strip()
            user_data[user_id]["finance_goal"] = goal
            
            income = get_safe_user_data(user_id, "monthly_income", 0)
            expense = get_safe_user_data(user_id, "monthly_expense", 0)
            savings = get_safe_user_data(user_id, "estimated_savings", 0)
            
            # Safe EMI suggestion ~40% of income
            safe_emi = int(income * EMI_SAFE_PERCENTAGE) if income else 0
            
            try:
                customer_info = {
                    "full_name": get_safe_user_data(user_id, "name", "Guest User"),
                    "phone": get_safe_user_data(user_id, "phone", "N/A"),
                    "address": get_safe_user_data(user_id, "city", "N/A"),
                }
                
                enquiry_info = {
                    "id": random.randint(1000, 9999),
                    "service_type": "FS_FINANCE",
                    "form_data": {
                        "requirements": (
                            "Finance Assistant – "
                            f"Income ₹{income:,}, Expenses ₹{expense:,}, "
                            f"Estimated savings ₹{savings:,}, Goal: {goal}"
                        ),
                        "budget_range": (
                            f"Indicative safe EMI (approx 40% of income): ₹{safe_emi:,}"
                        ),
                    },
                }
                
                pdf_result = pdf_generator.generate_invoice(customer_info, enquiry_info)
            except Exception as e:
                logger.error(f"Error in FS_FINANCE flow: {e}", exc_info=True)
                reset_user_session(user_id)
                return (
                    f"⚠️ Error generating Finance summary: {str(e)}.\n"
                    "Please try again later."
                )
            
            reset_user_session(user_id)
            
            return (
                "📊 Here is your Finance Assistant snapshot:\n\n"
                f"• Approx monthly income: ₹{income:,}\n"
                f"• Approx monthly expenses: ₹{expense:,}\n"
                f"• Potential savings: ₹{savings:,} per month\n"
                f"• Main goal: {goal}\n"
                f"• Indicative safe EMI capacity (40% of income): ₹{safe_emi:,}\n\n"
                f"{pdf_result}\n\n"
                "Our Finance Assistant team will prepare a simple budget, "
                "savings and EMI roadmap for you."
            )
    
    # MATERIAL SUPPLIER (FS_MATERIAL)
    if current_service == "FS_MATERIAL":
        if current_context == "waiting_for_material_type":
            material_type = user_input.strip().title()
            user_data[user_id]["material_type"] = material_type
            user_context[user_id] = "waiting_for_material_category"
            return (
                f"✅ Noted material: {material_type}.\n"
                "Which supplier category fits best?\n"
                "Options: Construction, Electrical, Plumbing, Paint, "
                "Hardware, Steel, Pipes & Fittings."
            )
        
        if current_context == "waiting_for_material_category":
            category = user_input.strip().title()
            user_data[user_id]["material_category"] = category
            user_context[user_id] = "waiting_for_material_quantity"
            return (
                f"✅ Category selected: {category}.\n"
                "Approx quantity required? "
                "(Example: 500 bags, 5000 bricks, 10 tons, 100 meters cable)"
            )
        
        if current_context == "waiting_for_material_quantity":
            quantity = user_input.strip()
            user_data[user_id]["material_quantity"] = quantity
            user_context[user_id] = "waiting_for_material_location"
            return (
                f"✅ Quantity noted: {quantity}.\n"
                "Which city/area do you need the material delivered to?"
            )
        
        if current_context == "waiting_for_material_location":
            is_valid, result = validate_input(user_input, "location")
            if not is_valid:
                return f"❌ {result}"
            
            location = result
            user_data[user_id]["material_location"] = location
            
            try:
                customer_info = {
                    "full_name": get_safe_user_data(user_id, "name", "Guest User"),
                    "phone": get_safe_user_data(user_id, "phone", "N/A"),
                    "address": location,
                }
                
                enquiry_info = {
                    "id": random.randint(1000, 9999),
                    "service_type": "FS_MATERIAL",
                    "form_data": {
                        "requirements": (
                            f"Category: {user_data[user_id]['material_category']} | "
                            f"Material: {user_data[user_id]['material_type']} | "
                            f"Quantity: {user_data[user_id]['material_quantity']} | "
                            f"Location: {location}"
                        ),
                        "budget_range": (
                            "Best quote from nearby verified suppliers"
                        ),
                    },
                }
                
                pdf_result = pdf_generator.generate_invoice(customer_info, enquiry_info)
                reset_user_session(user_id)
                
                return (
                    "🎉 Your material supplier inquiry has been submitted!\n\n"
                    f"{pdf_result}\n\n"
                    "We will match you with suppliers near your location "
                    "and share the best available quotes. 🧱"
                )
            except Exception as e:
                logger.error(f"Error in FS_MATERIAL flow: {e}", exc_info=True)
                reset_user_session(user_id)
                return (
                    f"⚠️ Error generating material quote: {str(e)}.\n"
                    f"Please try again or share details via email at {ADMIN_EMAIL}."
                )
    
    # SIMPLE FLOWS
    if current_service == "FS_LEGAL":
        reset_user_session(user_id)
        return (
            "⚖️ Thank you for reaching out for Legal & GST services.\n"
            f"Please email your detailed requirement to {ADMIN_EMAIL}.\n"
            "You will receive a callback within 24 hours."
        )
    
    if current_service == "FS_LAND":
        reset_user_session(user_id)
        return (
            "🏞️ Great decision to verify land before purchase.\n"
            f"Please email property documents and location details to {ADMIN_EMAIL}.\n"
            "Our experts will share a detailed report."
        )
    
    if current_service == "FS_REPAIR":
        reset_user_session(user_id)
        return (
            "🔧 Thanks for contacting FastSewa Repair & Maintenance.\n"
            "Please share your repair details (plumbing, electrical, AC, etc.)\n"
            f"at {ADMIN_EMAIL} and our team will schedule a visit."
        )
    
    # INTENT MATCHING
    for intent in data["intents"]:
        for pattern in intent["patterns"]:
            if pattern.lower() in user_input_lower:
                if "context_set" in intent:
                    user_context[user_id] = intent["context_set"]
                
                tag = intent["tag"]
                
                # Map intent tags to services
                tag_service_map = {
                    "construction": "FS_BUILD",
                    "security": "FS_SECURE",
                    "medical": "FS_MEDICAL",
                    "legal": "FS_LEGAL",
                    "land": "FS_LAND",
                    "repair": "FS_REPAIR",
                    "finance": "FS_FINANCE",
                    "material": "FS_MATERIAL",
                    "other_services": "FS_OTHER",
                }
                
                for key, service_code in tag_service_map.items():
                    if tag.startswith(key):
                        active_service[user_id] = service_code
                        break
                
                logger.debug(f"Intent matched: {tag} -> Service: {active_service.get(user_id)}")
                return random.choice(intent["responses"])
    
    # FALLBACK
    logger.debug(f"No intent matched for user {user_id}")
    return (
        "I did not fully understand that.\n\n"
        "I can help with:\n"
        "• Medical services 🏥\n"
        "• Land verification 🏞️\n"
        "• Repair & maintenance 🔧\n"
        "• Finance Assistant 💰\n"
        "• Material suppliers 🧱\n"
        "• Legal & GST ⚖️\n"
        "• Construction quotes 🏗️\n"
        "• Security guards 🛡️\n\n"
        "Please type which service you need."
    )


def main():
    """Main chatbot loop"""
    print("\n🤖 FastSewa Smart Assistant v1.0")
    print("=" * 50)
    print("Type 'quit' to exit | 'reset' to start over\n")
    
    while True:
        try:
            user_in = input("You: ").strip()
            
            if user_in.lower() in ["quit", "exit", "bye"]:
                print("Bot: Thank you for using FastSewa! Have a great day! 👋")
                logger.info("User exited chatbot")
                break
            
            if not user_in:
                print("Bot: Please type something to continue.")
                continue
            
            response = get_response(user_in)
            print(f"Bot: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nBot: Thank you for using FastSewa! Have a great day! 👋")
            logger.info("User interrupted chatbot")
            break
        except Exception as e:
            logger.error(f"Error in chatbot loop: {e}", exc_info=True)
            print("Bot: An error occurred. Please try again or contact support.")


if __name__ == "__main__":
    main()
