from flask import current_app
from flask_mail import Message
from app import mail


def send_enquiry_notification(enquiry):
    recipient = current_app.config["MAIL_RECIPIENT"]

    email = Message(
        subject=f"New Portfolio Enquiry: {enquiry.service}",
        recipients=[recipient],
        body=f"""
You have received a new enquiry through your portfolio website.

Name: {enquiry.name}
Email: {enquiry.email}
Service: {enquiry.service}

Message:
{enquiry.message}

Enquiry ID: {enquiry.id}
""",
    )

    mail.send(email)
