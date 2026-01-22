import json
from pathlib import Path

intents = {
  "intents": [
    {
      "tag": "greeting",
      "patterns": [
        "Hi",
        "Hello",
        "Hey",
        "Good morning",
        "Good evening",
        "Start",
        "Help",
        "Namaste",
        "Hi FastSewa"
      ],
      "responses": [
        "Hello! Welcome to FastSewa. I can assist you with: Construction, Security Guards, Legal & GST, Medical Services, Land Verification, Repair & Maintenance, Finance Assistant, and Material Suppliers. What do you need today?"
      ]
    },
    {
      "tag": "construction_start",
      "patterns": [
        "I want construction",
        "Build a house",
        "I need a home builder",
        "Construction quote",
        "New home design",
        "Renovation",
        "Building project",
        "Contractor needed"
      ],
      "responses": [
        "Great! I will help you generate a Construction quote instantly. First, what is the plot size? (Example: 1500 sqft)"
      ],
      "context_set": "waiting_for_plotsize"
    },
    {
      "tag": "security_start",
      "patterns": [
        "Need security guard",
        "Security services",
        "Hire guards",
        "Watchman needed",
        "Security for office",
        "Residential security"
      ],
      "responses": [
        "FastSewa SecureForce provides trained security personnel. Is this for residential or commercial property?"
      ],
      "context_set": "waiting_for_property_type"
    },
    {
      "tag": "medical_start",
      "patterns": [
        "I need a doctor",
        "Medical help",
        "Book appointment",
        "Doctor at home",
        "Nurse required",
        "Medical emergency"
      ],
      "responses": [
        "I can connect you with a medical professional. Please briefly describe the symptoms or requirements."
      ],
      "context_set": "waiting_for_symptoms"
    },
    {
      "tag": "legal_start",
      "patterns": [
        "GST registration",
        "Legal help",
        "Company registration",
        "Need lawyer",
        "GST filing",
        "Legal services"
      ],
      "responses": [
        "FastSewa Filings can assist with Legal and GST services. Please email admin@fastsewa.com with your requirements, and our legal team will contact you within 24 hours."
      ]
    },
    {
      "tag": "land_start",
      "patterns": [
        "Land verification",
        "Property check",
        "Title verification",
        "Verify land documents",
        "Property legal check"
      ],
      "responses": [
        "Land verification helps ensure safe property purchases. Please email the property details to admin@fastsewa.com for a detailed verification report."
      ]
    },
    {
      "tag": "repair_start",
      "patterns": [
        "Need repair",
        "Plumber needed",
        "Electrician required",
        "AC repair",
        "Home maintenance",
        "Fix something"
      ],
      "responses": [
        "FastSewa Repair and Maintenance can help. Please share which service you need (plumbing, electrical, carpentry, painting, etc.) at admin@fastsewa.com."
      ]
    },
    {
      "tag": "finance_start",
      "patterns": [
        "Finance assistant",
        "Budget planning",
        "Help with EMI",
        "Monthly budget",
        "Saving plan",
        "Tax planning",
        "Personal finance help",
        "Finance help",
        "Financial planning"
      ],
      "responses": [
        "FastSewa Finance Assistant will help you understand your income, expenses and savings. First, please share your approximate monthly income in rupees. Example: 30000."
      ],
      "context_set": "waiting_for_finance_income"
    },
    {
      "tag": "material_start",
      "patterns": [
        "Material supplier",
        "Need construction material",
        "Cement supplier",
        "Bricks supplier",
        "Rodi bajri supplier",
        "Sand supplier",
        "Aggregate supplier",
        "Building material",
        "Construction material quote"
      ],
      "responses": [
        "FastSewa can help you connect with trusted material suppliers. First, which material type do you need? Example: Cement, bricks, sand, rodi, steel."
      ],
      "context_set": "waiting_for_material_type"
    },
    {
      "tag": "vendor_start",
      "patterns": [
        "I want to register as a vendor",
        "Join as a partner",
        "I am a doctor",
        "I am a contractor",
        "Vendor signup",
        "Work with FastSewa",
        "Partner with you"
      ],
      "responses": [
        "We are onboarding partners for all services. Please email your credentials and service category to admin@fastsewa.com to join our vendor network."
      ]
    },
    {
      "tag": "thanks",
      "patterns": [
        "Thank you",
        "Thanks",
        "Appreciate it",
        "Great",
        "Perfect"
      ],
      "responses": [
        "You are welcome. Let me know if you need anything else.",
        "Happy to help. Feel free to reach out anytime."
      ]
    },
    {
      "tag": "goodbye",
      "patterns": [
        "Bye",
        "Goodbye",
        "See you",
        "Later",
        "Exit"
      ],
      "responses": [
        "Thank you for choosing FastSewa. Have a great day.",
        "Goodbye. Feel free to return anytime you need assistance."
      ]
    }
  ]
}

path = Path("intents.json")
path.write_text(json.dumps(intents, ensure_ascii=False, indent=2), encoding="utf-8")
print("intents.json rewritten successfully")
