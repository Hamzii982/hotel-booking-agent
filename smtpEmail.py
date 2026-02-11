import smtplib
from email.message import EmailMessage
from langchain.tools import tool
from dotenv import load_dotenv
import os

load_dotenv()

@tool
def send_booking_email(
    to_email: str,
    hotel_name: str,
    address: str,
    checkin: str,
    price: float,
    currency: str,
    booking_id: str
) -> str:
    '''
    Send Booking confirmation email to the user
    '''
    msg = EmailMessage()
    msg["Subject"] = f"Hotel Booking Confirmation — {hotel_name}"
    msg["From"] = "hamza.mehmood99825@gmail.com"
    msg["To"] = to_email

    msg.set_content(f"""
Booking Confirmed

Hotel: {hotel_name}
Address: {address}
Check-in: {checkin}
Price: {price} {currency}
Booking ID: {booking_id}

Thank you.
""")
    
    print(msg.get_body())

    # with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    #     smtp.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASS"))
    #     smtp.send_message(msg)

    return "email_sent"
