import json
import os
import re
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

try:
    from .data import properties
    from .models import InquiryRequest, SearchRequest
except ImportError:
    from data import properties
    from models import InquiryRequest, SearchRequest

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).with_name(".env"))
except ImportError:
    pass

app = FastAPI(title="PropertyMatch API")
INQUIRIES_FILE = Path(__file__).with_name("inquiries.json")
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


def extract_bedrooms(message: str) -> int | None:
    match = re.search(r"\b(\d+)\s*(?:bed(?:room)?s?)\b", message, re.IGNORECASE)
    return int(match.group(1)) if match else None


def extract_max_price(message: str) -> int | None:
    normalized = message.lower().replace(",", "")
    match = re.search(r"(?:₦|n|naira\s*)?(\d+(?:\.\d+)?)\s*(million|m)\b", normalized)
    if match:
        return int(float(match.group(1)) * 1_000_000)

    match = re.search(r"(?:₦|n|naira\s*)(\d{6,})\b", normalized)
    return int(match.group(1)) if match else None


def save_inquiry(inquiry: dict) -> None:
    existing = []
    if INQUIRIES_FILE.exists():
        existing = json.loads(INQUIRIES_FILE.read_text())
    existing.append(inquiry)
    INQUIRIES_FILE.write_text(json.dumps(existing, indent=2))


def send_seller_email(inquiry: dict, property_title: str) -> bool:
    host = os.getenv("SMTP_HOST")
    sender = os.getenv("SMTP_FROM_EMAIL")
    recipient = os.getenv("SELLER_NOTIFICATION_EMAIL")
    if not host or not sender or not recipient:
        return False

    email = EmailMessage()
    email["Subject"] = f"New PropertyMatch inquiry: {property_title}"
    email["From"] = sender
    email["To"] = recipient
    email.set_content(
        f"A buyer is interested in {property_title}.\n\n"
        f"Name: {inquiry['buyer_name']}\n"
        f"Email: {inquiry['buyer_email']}\n"
        f"Phone: {inquiry['buyer_phone'] or 'Not provided'}\n"
        f"Message: {inquiry['message'] or 'No message provided'}\n"
    )

    port = int(os.getenv("SMTP_PORT", "587"))
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    with smtplib.SMTP(host, port, timeout=15) as smtp:
        smtp.starttls()
        if username and password:
            smtp.login(username, password)
        smtp.send_message(email)
    return True


@app.get("/")
def root():
    return {"message": "PropertyMatch API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/properties")
def get_properties():
    return properties


@app.post("/search")
def search(request: SearchRequest):
    message = request.message.strip()
    lower_message = message.lower()
    bedrooms = extract_bedrooms(message)
    max_price = extract_max_price(message)

    matches = properties
    locations = {property.location.lower() for property in properties}
    requested_locations = [location for location in locations if location in lower_message]

    if requested_locations:
        matches = [property for property in matches if property.location.lower() in requested_locations]
    if bedrooms is not None:
        matches = [property for property in matches if property.bedrooms == bedrooms]
    if max_price is not None:
        matches = [property for property in matches if property.price <= max_price]

    return {
        "message": message,
        "count": len(matches),
        "properties": matches,
    }


@app.post("/inquiries")
def create_inquiry(request: InquiryRequest):
    property = next((item for item in properties if item.id == request.property_id), None)
    if property is None:
        raise HTTPException(status_code=404, detail="Property not found.")
    if not request.buyer_name.strip() or "@" not in request.buyer_email:
        raise HTTPException(status_code=422, detail="Enter your name and a valid email address.")

    inquiry = {
        "property_id": property.id,
        "property_title": property.title,
        "buyer_name": request.buyer_name.strip(),
        "buyer_email": request.buyer_email.strip(),
        "buyer_phone": request.buyer_phone.strip(),
        "message": request.message.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    save_inquiry(inquiry)

    try:
        email_sent = send_seller_email(inquiry, property.title)
    except (OSError, smtplib.SMTPException) as error:
        raise HTTPException(
            status_code=503,
            detail="Your inquiry was saved, but the seller email could not be sent.",
        ) from error

    return {
        "message": "Your interest has been sent to the seller." if email_sent else "Your interest was saved. Configure SMTP to email the seller.",
        "email_sent": email_sent,
    }
