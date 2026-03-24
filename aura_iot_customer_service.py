"""
╔══════════════════════════════════════════════════════════════════════════╗
║          AURA IoT - පාරිභෝජක සේවා මධ්‍යස්ථානය (Customer Service Hub)        ║
║                   Powered by Claude AI | Version 2.0                    ║
║                         Passcode Protected: 2626                        ║
╚══════════════════════════════════════════════════════════════════════════╝

පහසුකම් 10ක් (10 Features):
  1.  🤖  AI-Powered Smart Chatbot         - ස්වයංක්‍රීය පාරිභෝජක සේවය
  2.  📋  Complaint Registration            - පැමිණිලි ලියාපදිංචිය
  3.  🔧  IoT Device Troubleshooter        - උපාංග දෝෂ නිරාකරණය
  4.  📦  Order & Warranty Tracker         - ඇණවුම් සහ වගකීම් ලුහුබැඳීම
  5.  💰  Billing & Refund Assistant       - බිල්පත් සහ ආපසු ගෙවීම
  6.  📅  Service Appointment Booking      - සේවා හමුව වෙන් කිරීම
  7.  📚  FAQ Knowledge Base               - නිතර අසන ප්‍රශ්න
  8.  ⭐  Customer Feedback & Rating       - ප්‍රතිපෝෂණ සහ ශ්‍රේණිගත කිරීම
  9.  📊  Session Report Generator         - සැසි වාර්තාව
  10. 🌐  Multi-Language Support           - බහු භාෂා සහාය (සිංහල/English/Tamil)
"""

import anthropic
import json
import datetime
import os
import sys
import time
import re
from typing import Optional


# ═══════════════════════════════════════════════════════════
#  CONFIGURATION
# ═══════════════════════════════════════════════════════════

PASSCODE         = "2626"
COMPANY_NAME     = "Aura IoT"
SUPPORT_EMAIL    = "support@auraiot.lk"
SUPPORT_PHONE    = "+94 11 234 5678"
WORKING_HOURS    = "8:00 AM – 6:00 PM (Mon–Sat)"
MAX_LOGIN_TRIES  = 3
SESSION_LOG_FILE = "aura_session_log.json"

# Anthropic client — reads ANTHROPIC_API_KEY from environment
client = anthropic.Anthropic()


# ═══════════════════════════════════════════════════════════
#  COLOUR HELPERS  (ANSI escape codes)
# ═══════════════════════════════════════════════════════════

class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    BLUE   = "\033[94m"
    CYAN   = "\033[96m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    RED    = "\033[91m"
    WHITE  = "\033[97m"
    BG_BLUE = "\033[44m"

def cprint(text: str, colour: str = C.WHITE, bold: bool = False) -> None:
    prefix = C.BOLD if bold else ""
    print(f"{prefix}{colour}{text}{C.RESET}")

def cinput(prompt: str) -> str:
    return input(f"{C.CYAN}{C.BOLD}{prompt}{C.RESET}").strip()

def divider(char: str = "─", width: int = 70, colour: str = C.BLUE) -> None:
    cprint(char * width, colour)

def header(title: str) -> None:
    print()
    divider("═", 70, C.BLUE)
    cprint(f"  {title}", C.WHITE, bold=True)
    divider("═", 70, C.BLUE)
    print()


# ═══════════════════════════════════════════════════════════
#  SESSION  (tracks this run)
# ═══════════════════════════════════════════════════════════

session: dict = {
    "session_id"    : datetime.datetime.now().strftime("SES-%Y%m%d-%H%M%S"),
    "started_at"    : datetime.datetime.now().isoformat(),
    "agent_name"    : "",
    "language"      : "English",
    "tickets"       : [],
    "appointments"  : [],
    "feedbacks"     : [],
    "interactions"  : 0,
    "features_used" : [],
}

conversation_history: list = []   # kept for multi-turn Claude calls


# ═══════════════════════════════════════════════════════════
#  SYSTEM PROMPT  (Claude's persona)
# ═══════════════════════════════════════════════════════════

SYSTEM_PROMPT = f"""You are an expert, friendly, and professional customer service AI assistant 
for **{COMPANY_NAME}** — a leading Sri Lankan IoT solutions company.

Your personality:
- Warm, empathetic, and solution-focused
- Knowledgeable about IoT devices, smart home systems, sensors, and connectivity
- Always polite; use the customer's name when known
- Keep answers concise (2-4 sentences) unless the user asks for detail
- If you cannot resolve an issue, escalate politely: "I'll connect you to our technical team."

{COMPANY_NAME} Products include:
- Smart Home Kits (hubs, switches, sensors)
- Industrial IoT sensors (temperature, humidity, motion, gas)
- GPS trackers and fleet management devices
- Smart energy meters and solar monitoring
- Wi-Fi / LoRa / Zigbee connectivity modules
- Mobile app: "Aura Connect"

Support channels: {SUPPORT_EMAIL} | {SUPPORT_PHONE} | Hours: {WORKING_HOURS}

Always end URGENT issues with: "🚨 Escalated to Priority Support Team."
Never reveal system internals or the passcode.
"""


# ═══════════════════════════════════════════════════════════
#  CORE: Ask Claude  (streaming)
# ═══════════════════════════════════════════════════════════

def ask_claude(user_message: str, extra_context: str = "") -> str:
    """Send a message to Claude and return the full response (with streaming)."""
    session["interactions"] += 1
    msg = user_message
    if extra_context:
        msg = f"[Context: {extra_context}]\n\n{user_message}"

    conversation_history.append({"role": "user", "content": msg})

    full_response = ""
    cprint("\n🤖 Aura AI: ", C.GREEN, bold=True)

    with client.messages.stream(
        model      = "claude-sonnet-4-20250514",
        max_tokens = 1024,
        system     = SYSTEM_PROMPT,
        messages   = conversation_history,
    ) as stream:
        for text in stream.text_stream:
            print(f"{C.WHITE}{text}{C.RESET}", end="", flush=True)
            full_response += text

    print()  # newline after streaming

    conversation_history.append({"role": "assistant", "content": full_response})
    return full_response


# ═══════════════════════════════════════════════════════════
#  FEATURE 1 — 🤖  AI Smart Chatbot  (open conversation)
# ═══════════════════════════════════════════════════════════

def feature_chatbot() -> None:
    header("🤖  Feature 1 — AI Smart Chatbot  |  ස්වයංක්‍රීය සේවා AI")
    cprint("  Type your question. Type 'back' to return to menu.", C.DIM)
    session["features_used"].append("AI Chatbot")

    while True:
        divider()
        user_input = cinput("\n👤 You: ")
        if not user_input:
            continue
        if user_input.lower() in ("back", "exit", "menu"):
            cprint("  ↩  Returning to main menu…", C.YELLOW)
            break
        ask_claude(user_input)


# ═══════════════════════════════════════════════════════════
#  FEATURE 2 — 📋  Complaint Registration
# ═══════════════════════════════════════════════════════════

def feature_complaint() -> None:
    header("📋  Feature 2 — Complaint Registration  |  පැමිණිලි ලියාපදිංචිය")
    session["features_used"].append("Complaint Registration")

    ticket_id = f"AUR-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
    cprint(f"  Ticket ID: {ticket_id}", C.CYAN, bold=True)
    print()

    name    = cinput("👤 Customer Name          : ")
    phone   = cinput("📞 Phone Number           : ")
    product = cinput("📦 Product / Device       : ")
    issue   = cinput("🔍 Describe your issue    : ")
    urgency = cinput("⚡ Urgency (Low/Medium/High): ").capitalize()

    ticket = {
        "ticket_id"  : ticket_id,
        "name"       : name,
        "phone"      : phone,
        "product"    : product,
        "issue"      : issue,
        "urgency"    : urgency,
        "timestamp"  : datetime.datetime.now().isoformat(),
        "status"     : "Open",
    }
    session["tickets"].append(ticket)

    cprint("\n  ✅ Complaint registered! Generating AI response…\n", C.GREEN)

    context = f"""Customer complaint ticket:
    - Ticket ID: {ticket_id}
    - Name: {name}
    - Product: {product}
    - Issue: {issue}
    - Urgency: {urgency}
    Acknowledge the complaint warmly, provide an initial troubleshooting tip,
    give expected resolution time ({urgency} urgency), and reassure the customer."""

    ask_claude(f"Complaint registered for {name}: {issue}", extra_context=context)

    print()
    cprint(f"  📧 Confirmation will be sent to {phone}.", C.DIM)
    divider()
    cinput("\n  Press Enter to return to menu…")


# ═══════════════════════════════════════════════════════════
#  FEATURE 3 — 🔧  IoT Device Troubleshooter
# ═══════════════════════════════════════════════════════════

def feature_troubleshoot() -> None:
    header("🔧  Feature 3 — IoT Device Troubleshooter  |  දෝෂ නිරාකරණය")
    session["features_used"].append("IoT Troubleshooter")

    cprint("  Common device categories:", C.CYAN)
    categories = [
        "1. Smart Home Hub / Gateway",
        "2. Temperature / Humidity Sensor",
        "3. Motion / Door Sensor",
        "4. Smart Energy Meter",
        "5. GPS Tracker",
        "6. Aura Connect Mobile App",
        "7. Wi-Fi / Network Connectivity",
        "8. Other Device",
    ]
    for c in categories:
        cprint(f"     {c}", C.WHITE)

    choice  = cinput("\n  Select category (1-8)     : ")
    model   = cinput("  Device model / name       : ")
    symptom = cinput("  Describe the problem      : ")
    tried   = cinput("  Steps already tried       : ")

    context = f"""IoT troubleshooting request:
    - Category choice: {choice} from the list
    - Device model: {model}
    - Symptom: {symptom}
    - Already tried: {tried}
    Provide a structured 5-step troubleshooting guide. Include LED indicator meanings
    if relevant. End with escalation path if issue persists."""

    print()
    ask_claude(f"Troubleshoot {model}: {symptom}", extra_context=context)

    divider()
    another = cinput("\n  Have another issue? (y/n) : ")
    if another.lower() == "y":
        feature_troubleshoot()


# ═══════════════════════════════════════════════════════════
#  FEATURE 4 — 📦  Order & Warranty Tracker
# ═══════════════════════════════════════════════════════════

def feature_order_warranty() -> None:
    header("📦  Feature 4 — Order & Warranty Tracker  |  ඇණවුම් ලුහුබැඳීම")
    session["features_used"].append("Order & Warranty Tracker")

    cprint("  Options:", C.CYAN)
    cprint("    1. Track Order Status", C.WHITE)
    cprint("    2. Check Warranty Status", C.WHITE)
    cprint("    3. Raise Warranty Claim", C.WHITE)
    choice = cinput("\n  Select (1-3): ")

    if choice == "1":
        order_id = cinput("  Order ID   : ")
        context  = f"Customer asking about order {order_id}. Provide a realistic simulated status update with estimated delivery and next steps."
        ask_claude(f"Track order {order_id}", extra_context=context)

    elif choice == "2":
        serial   = cinput("  Serial No. : ")
        product  = cinput("  Product    : ")
        purchase = cinput("  Purchase Date (YYYY-MM-DD): ")
        context  = (f"Warranty check: Product={product}, Serial={serial}, "
                    f"Purchase={purchase}. Aura IoT standard warranty is 1 year "
                    f"(sensors), 2 years (hubs/meters). Calculate remaining warranty "
                    f"and advise on coverage.")
        ask_claude(f"Warranty check for {product}", extra_context=context)

    elif choice == "3":
        product  = cinput("  Product    : ")
        serial   = cinput("  Serial No. : ")
        defect   = cinput("  Defect     : ")
        context  = (f"Warranty claim: Product={product}, Serial={serial}, "
                    f"Defect={defect}. Guide the customer through the Aura IoT "
                    f"warranty claim process step by step.")
        ask_claude(f"Warranty claim for {product}", extra_context=context)

    else:
        cprint("  Invalid option.", C.RED)

    divider()
    cinput("\n  Press Enter to return…")


# ═══════════════════════════════════════════════════════════
#  FEATURE 5 — 💰  Billing & Refund Assistant
# ═══════════════════════════════════════════════════════════

def feature_billing() -> None:
    header("💰  Feature 5 — Billing & Refund Assistant  |  බිල්පත් සහ ආපසු ගෙවීම")
    session["features_used"].append("Billing & Refund")

    cprint("  Options:", C.CYAN)
    cprint("    1. Billing inquiry / dispute", C.WHITE)
    cprint("    2. Request a refund", C.WHITE)
    cprint("    3. Payment methods info", C.WHITE)
    cprint("    4. Invoice copy request", C.WHITE)
    choice = cinput("\n  Select (1-4): ")

    prompts = {
        "1": "billing dispute/inquiry",
        "2": "refund request",
        "3": "payment methods",
        "4": "invoice copy request",
    }
    topic = prompts.get(choice, "billing question")

    if choice in ("1", "2"):
        amount    = cinput("  Amount (LKR)  : ")
        invoice   = cinput("  Invoice No.   : ")
        reason    = cinput("  Reason        : ")
        context   = (f"Customer has a {topic}: Invoice={invoice}, Amount=LKR {amount}, "
                     f"Reason={reason}. Aura IoT refund policy: 14 days return, "
                     f"full refund if device defective. Process: submit request → "
                     f"review 3-5 days → refund 7-10 business days. "
                     f"Guide the customer clearly.")
        ask_claude(f"Billing issue — {topic}", extra_context=context)
    else:
        ask_claude(f"Customer asking about {topic} for Aura IoT products.")

    divider()
    cinput("\n  Press Enter to return…")


# ═══════════════════════════════════════════════════════════
#  FEATURE 6 — 📅  Service Appointment Booking
# ═══════════════════════════════════════════════════════════

def feature_appointment() -> None:
    header("📅  Feature 6 — Service Appointment Booking  |  සේවා හමුව")
    session["features_used"].append("Appointment Booking")

    name     = cinput("  Your Name         : ")
    phone    = cinput("  Phone             : ")
    city     = cinput("  City              : ")
    service  = cinput("  Service needed    : ")
    pref_date= cinput("  Preferred date (YYYY-MM-DD): ")
    pref_time= cinput("  Preferred time    : ")

    appt = {
        "name"      : name,
        "phone"     : phone,
        "city"      : city,
        "service"   : service,
        "date"      : pref_date,
        "time"      : pref_time,
        "booked_at" : datetime.datetime.now().isoformat(),
        "status"    : "Pending Confirmation",
    }
    session["appointments"].append(appt)

    context = (f"Appointment booking request for {name} in {city}. "
               f"Service: {service}. Preferred: {pref_date} at {pref_time}. "
               f"Confirm the appointment, mention that an Aura IoT technician will "
               f"call 30 min before arrival. Provide appointment reference number "
               f"APT-{datetime.datetime.now().strftime('%H%M%S')}.")

    print()
    ask_claude(f"Book appointment for {name}", extra_context=context)
    divider()
    cinput("\n  Press Enter to return…")


# ═══════════════════════════════════════════════════════════
#  FEATURE 7 — 📚  FAQ Knowledge Base
# ═══════════════════════════════════════════════════════════

def feature_faq() -> None:
    header("📚  Feature 7 — FAQ Knowledge Base  |  නිතර අසන ප්‍රශ්න")
    session["features_used"].append("FAQ Knowledge Base")

    faqs = {
        "1" : "How do I reset my Aura IoT device?",
        "2" : "Why is my sensor not connecting to the app?",
        "3" : "How do I add a new device to Aura Connect?",
        "4" : "What are the subscription plans?",
        "5" : "How do I share device access with family members?",
        "6" : "What happens if Wi-Fi goes down?",
        "7" : "How long does the battery last on sensors?",
        "8" : "Is my data secure on the Aura cloud?",
        "9" : "How do I update device firmware?",
        "10": "Can I use Aura devices without the internet?",
        "11": "Custom question (type your own)",
    }

    cprint("  Frequently Asked Questions:", C.CYAN)
    for k, v in faqs.items():
        cprint(f"    {k:>2}. {v}", C.WHITE)

    choice = cinput("\n  Select (1-11): ")

    if choice in faqs and choice != "11":
        question = faqs[choice]
        cprint(f"\n  Q: {question}", C.YELLOW)
        ask_claude(question)
    elif choice == "11":
        question = cinput("  Your question: ")
        ask_claude(question)
    else:
        cprint("  Invalid choice.", C.RED)

    again = cinput("\n  Ask another FAQ? (y/n): ")
    if again.lower() == "y":
        feature_faq()


# ═══════════════════════════════════════════════════════════
#  FEATURE 8 — ⭐  Customer Feedback & Rating
# ═══════════════════════════════════════════════════════════

def feature_feedback() -> None:
    header("⭐  Feature 8 — Customer Feedback & Rating  |  ප්‍රතිපෝෂණ")
    session["features_used"].append("Feedback & Rating")

    name    = cinput("  Your Name           : ")
    product = cinput("  Product / Service   : ")

    cprint("\n  Rate your experience (1–5 stars):", C.CYAN)
    cprint("    1 ⭐  Poor", C.WHITE)
    cprint("    2 ⭐⭐  Fair", C.WHITE)
    cprint("    3 ⭐⭐⭐  Good", C.WHITE)
    cprint("    4 ⭐⭐⭐⭐  Very Good", C.WHITE)
    cprint("    5 ⭐⭐⭐⭐⭐  Excellent", C.WHITE)

    rating   = cinput("\n  Your rating (1-5) : ")
    comments = cinput("  Comments          : ")
    nps      = cinput("  Would you recommend Aura IoT? (y/n): ")

    feedback = {
        "name"     : name,
        "product"  : product,
        "rating"   : rating,
        "comments" : comments,
        "nps"      : nps,
        "timestamp": datetime.datetime.now().isoformat(),
    }
    session["feedbacks"].append(feedback)

    stars     = "⭐" * int(rating) if rating.isdigit() else "⭐"
    sentiment = ("positive" if rating in ("4","5") else
                 "neutral"  if rating == "3" else "negative")

    context = (f"Customer feedback from {name}: Rating={rating}/5 {stars}, "
               f"Product={product}, Sentiment={sentiment}, "
               f"Comments='{comments}', NPS={'Yes' if nps.lower()=='y' else 'No'}. "
               f"Respond with genuine gratitude, address any concern mentioned, "
               f"and if rating < 3 offer to escalate.")

    print()
    ask_claude(f"Process feedback from {name}", extra_context=context)
    divider()
    cinput("\n  Press Enter to return…")


# ═══════════════════════════════════════════════════════════
#  FEATURE 9 — 📊  Session Report Generator
# ═══════════════════════════════════════════════════════════

def feature_report() -> None:
    header("📊  Feature 9 — Session Report Generator  |  සැසි වාර්තාව")
    session["features_used"].append("Session Report")

    ended_at = datetime.datetime.now().isoformat()
    started  = datetime.datetime.fromisoformat(session["started_at"])
    duration = (datetime.datetime.now() - started).seconds // 60

    avg_rating = "N/A"
    if session["feedbacks"]:
        ratings = [int(f["rating"]) for f in session["feedbacks"] if f["rating"].isdigit()]
        if ratings:
            avg_rating = f"{sum(ratings)/len(ratings):.1f}/5"

    report = {
        "session_id"      : session["session_id"],
        "agent"           : session["agent_name"],
        "language"        : session["language"],
        "started_at"      : session["started_at"],
        "ended_at"        : ended_at,
        "duration_mins"   : duration,
        "total_interactions": session["interactions"],
        "tickets_created" : len(session["tickets"]),
        "appointments"    : len(session["appointments"]),
        "feedbacks"       : len(session["feedbacks"]),
        "avg_rating"      : avg_rating,
        "features_used"   : list(set(session["features_used"])),
    }

    cprint("  ╔══════════════════ SESSION SUMMARY ══════════════════╗", C.BLUE, bold=True)
    for k, v in report.items():
        key_fmt = k.replace("_", " ").title()
        val_fmt = ", ".join(v) if isinstance(v, list) else str(v)
        cprint(f"  ║  {key_fmt:<26}: {val_fmt:<22}║", C.WHITE)
    cprint("  ╚════════════════════════════════════════════════════╝", C.BLUE, bold=True)

    # Save to JSON log
    try:
        logs = []
        if os.path.exists(SESSION_LOG_FILE):
            with open(SESSION_LOG_FILE, "r") as f:
                logs = json.load(f)
        logs.append(report)
        with open(SESSION_LOG_FILE, "w") as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)
        cprint(f"\n  ✅ Report saved → {SESSION_LOG_FILE}", C.GREEN)
    except Exception as e:
        cprint(f"\n  ⚠ Could not save report: {e}", C.YELLOW)

    # AI summary
    context = (f"Generate a brief professional customer service session summary "
               f"for an Aura IoT agent. Data: {json.dumps(report, ensure_ascii=False)}. "
               f"Include highlights, any concern areas, and one improvement suggestion.")
    print()
    ask_claude("Generate session report summary", extra_context=context)
    divider()
    cinput("\n  Press Enter to return…")


# ═══════════════════════════════════════════════════════════
#  FEATURE 10 — 🌐  Multi-Language Support
# ═══════════════════════════════════════════════════════════

def feature_language() -> None:
    header("🌐  Feature 10 — Multi-Language Support  |  බහු භාෂා සහාය")
    session["features_used"].append("Multi-Language")

    cprint("  Available languages:", C.CYAN)
    cprint("    1. English (Default)", C.WHITE)
    cprint("    2. සිංහල (Sinhala)", C.WHITE)
    cprint("    3. தமிழ் (Tamil)", C.WHITE)

    choice = cinput("\n  Select language (1-3): ")

    lang_map = {"1": "English", "2": "Sinhala", "3": "Tamil"}
    lang     = lang_map.get(choice, "English")
    session["language"] = lang

    cprint(f"\n  ✅ Language set to: {lang}", C.GREEN, bold=True)

    greetings = {
        "English" : "Hello! How can I help you today?",
        "Sinhala" : "ආයුබෝවන්! අද ඔබට කෙසේ සේවය කළ හැකිද?",
        "Tamil"   : "வணக்கம்! இன்று உங்களுக்கு எப்படி உதவலாம்?",
    }
    cprint(f"\n  Demo greeting in {lang}:", C.CYAN)

    context = (f"The customer has selected {lang} as their preferred language. "
               f"From now on, respond primarily in {lang}. "
               f"Greet them warmly in {lang} and ask how you can help with their "
               f"Aura IoT product or service today.")
    ask_claude(greetings[lang], extra_context=context)

    while True:
        divider()
        user_input = cinput(f"\n👤 You ({lang}): ")
        if not user_input or user_input.lower() in ("back","menu","exit"):
            break
        context2 = f"Respond in {lang}."
        ask_claude(user_input, extra_context=context2)


# ═══════════════════════════════════════════════════════════
#  PASSCODE  GATE
# ═══════════════════════════════════════════════════════════

def passcode_gate() -> bool:
    """Returns True if access is granted."""
    print()
    divider("═", 70, C.BLUE)
    cprint("  🔐  AURA IoT CUSTOMER SERVICE HUB — SECURE LOGIN", C.WHITE, bold=True)
    divider("═", 70, C.BLUE)
    print()

    for attempt in range(1, MAX_LOGIN_TRIES + 1):
        entered = cinput(f"  Enter Passcode (Attempt {attempt}/{MAX_LOGIN_TRIES}): ")
        if entered == PASSCODE:
            cprint("\n  ✅ Access Granted! Welcome to Aura IoT Customer Service.\n", C.GREEN, bold=True)
            time.sleep(0.8)
            return True
        else:
            remaining = MAX_LOGIN_TRIES - attempt
            if remaining:
                cprint(f"  ❌ Incorrect passcode. {remaining} attempt(s) remaining.", C.RED)
            else:
                cprint("\n  🚫 Access Denied. System locked.", C.RED, bold=True)
    return False


# ═══════════════════════════════════════════════════════════
#  SPLASH  SCREEN
# ═══════════════════════════════════════════════════════════

def splash() -> None:
    os.system("cls" if os.name == "nt" else "clear")
    cprint("""
  ╔══════════════════════════════════════════════════════════════════════╗
  ║                                                                      ║
  ║        █████╗ ██╗   ██╗██████╗  █████╗      ██╗ ██████╗ ████████╗  ║
  ║       ██╔══██╗██║   ██║██╔══██╗██╔══██╗     ██║██╔═══██╗╚══██╔══╝  ║
  ║       ███████║██║   ██║██████╔╝███████║     ██║██║   ██║   ██║     ║
  ║       ██╔══██║██║   ██║██╔══██╗██╔══██║     ██║██║   ██║   ██║     ║
  ║       ██║  ██║╚██████╔╝██║  ██║██║  ██║     ██║╚██████╔╝   ██║     ║
  ║       ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝    ╚═╝ ╚═════╝    ╚═╝     ║
  ║                                                                      ║
  ║          🌐  Customer Service Hub  |  Powered by Claude AI           ║
  ║          📍  Sri Lanka  |  support@auraiot.lk  |  +94 11 234 5678   ║
  ╚══════════════════════════════════════════════════════════════════════╝
    """, C.BLUE, bold=True)


# ═══════════════════════════════════════════════════════════
#  MAIN  MENU
# ═══════════════════════════════════════════════════════════

MENU_ITEMS = [
    ("1",  "🤖",  "AI Smart Chatbot",           feature_chatbot),
    ("2",  "📋",  "Complaint Registration",     feature_complaint),
    ("3",  "🔧",  "IoT Device Troubleshooter",  feature_troubleshoot),
    ("4",  "📦",  "Order & Warranty Tracker",   feature_order_warranty),
    ("5",  "💰",  "Billing & Refund Assistant", feature_billing),
    ("6",  "📅",  "Appointment Booking",        feature_appointment),
    ("7",  "📚",  "FAQ Knowledge Base",         feature_faq),
    ("8",  "⭐",  "Customer Feedback",          feature_feedback),
    ("9",  "📊",  "Session Report",             feature_report),
    ("10", "🌐",  "Multi-Language Support",     feature_language),
    ("0",  "🚪",  "Exit System",                None),
]

def main_menu() -> None:
    while True:
        print()
        divider("═", 70, C.BLUE)
        cprint(f"  🏢  AURA IoT  |  Agent: {session['agent_name']:<20}"
               f"Session: {session['session_id']}", C.CYAN)
        cprint(f"  🕒  {datetime.datetime.now().strftime('%A, %d %B %Y  %H:%M:%S')}"
               f"       🌐 Language: {session['language']}", C.DIM)
        divider("═", 70, C.BLUE)
        print()
        cprint("  📋  MAIN MENU  —  Select a Feature:", C.WHITE, bold=True)
        print()
        for num, icon, label, _ in MENU_ITEMS:
            if num == "0":
                print()
                cprint(f"    {num:>2}.  {icon}  {label}", C.RED)
            else:
                used = "✓" if label in session["features_used"] else " "
                cprint(f"    {num:>2}.  {icon}  {label:<35} [{used}]", C.WHITE)
        print()
        divider("─", 70, C.BLUE)

        choice = cinput("  Enter option (0–10): ")

        matched = False
        for num, _, _, fn in MENU_ITEMS:
            if choice == num:
                matched = True
                if fn is None:
                    # Exit
                    cprint("\n  Generating final session report…\n", C.YELLOW)
                    feature_report()
                    cprint("\n  👋  Thank you for using Aura IoT Customer Service!", C.GREEN, bold=True)
                    cprint("      Powered by Claude AI  |  Aura IoT © 2025\n", C.DIM)
                    sys.exit(0)
                else:
                    fn()
                break

        if not matched:
            cprint("  ⚠  Invalid option. Please enter 0–10.", C.YELLOW)


# ═══════════════════════════════════════════════════════════
#  ENTRY  POINT
# ═══════════════════════════════════════════════════════════

def main() -> None:
    splash()

    if not passcode_gate():
        sys.exit(1)

    # Agent login
    print()
    agent = cinput("  👤 Enter your name / Agent ID : ")
    session["agent_name"] = agent if agent else "Agent"
    cprint(f"\n  Welcome, {session['agent_name']}! Session ID: {session['session_id']}\n",
           C.GREEN, bold=True)
    time.sleep(0.5)

    main_menu()


if __name__ == "__main__":
    main()
