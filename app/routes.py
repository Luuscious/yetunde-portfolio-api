from flask import Blueprint, jsonify, request, current_app
from app import db, limiter
from app.models import Enquiry
from email_validator import validate_email, EmailNotValidError
from app.email_service import send_enquiry_notification

main = Blueprint("main", __name__)
ALLOWED_SERVICES = {
    "website-development",
    "frontend-development",
    "web-application",
    "maintenance",
    "consultation",
}


@main.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy", "message": "Portfolio API is running"}), 200


@main.route("/contact", methods=["POST"])
@limiter.limit("5 per hour")
def submit_contact():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must contain a valid JSON object."}), 400

    if data.get("website"):
        return jsonify({"error": "Unable to process your submission."}), 400

    required_fields = ("name", "email", "service", "message")

    if any(field not in data for field in required_fields):
        return jsonify({"error": "All fields are required."}), 400

    name = data.get("name")
    email = data.get("email")
    service = data.get("service")
    message = data.get("message")

    if not all(isinstance(value, str) for value in [name, email, service, message]):
        return jsonify({"error": "All fields must contain text."}), 400

    name = name.strip()
    email = email.strip()
    service = service.strip()
    message = message.strip()

    if not all([name, email, service, message]):
        return jsonify({"error": "All fields are required."}), 400

    if service not in ALLOWED_SERVICES:
        return jsonify({"error": "Please select a valid service."}), 400

    if len(name) > 120 or len(email) > 254 or len(service) > 50:
        return jsonify({"error": "One or more fields exceed the allowed length."}), 400

    if len(message) > 5000:
        return jsonify({"error": "Your message must not exceed 5,000 characters."}), 400

    try:
        email_info = validate_email(email, check_deliverability=False)
        email = email_info.normalized
        if len(email) > 254:
            return jsonify({"error": "Please provide a valid email address."}), 400
    except EmailNotValidError:
        return jsonify({"error": "Please provide a valid email address."}), 400

    new_enquiry = Enquiry(name=name, email=email, service=service, message=message)

    try:
        db.session.add(new_enquiry)
        db.session.commit()

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to save contact enquiry.")

        return (
            jsonify(
                {
                    "error": "Unable to submit your enquiry at this time. Please try again."
                }
            ),
            500,
        )

    try:
        send_enquiry_notification(new_enquiry)
    except Exception:
        current_app.logger.exception("Enquiry saved, but email notification failed.")

    return (
        jsonify(
            {
                "message": "Your enquiry has been submitted successfully.",
                "enquiry_id": new_enquiry.id,
            }
        ),
        201,
    )
