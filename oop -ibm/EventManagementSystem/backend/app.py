"""Flask app: HTTP routes translate requests into EventManager operations."""

from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from .event_manager import EventManager
from .sample_data import create_sample_events

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
manager = EventManager(create_sample_events())


@app.get("/")
def home_page():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/events")
def events_page():
    return send_from_directory(FRONTEND_DIR, "events.html")


@app.get("/booking")
def booking_page():
    return send_from_directory(FRONTEND_DIR, "booking.html")


@app.get("/my-bookings")
def bookings_page():
    return send_from_directory(FRONTEND_DIR, "my-bookings.html")


@app.get("/api/events/search")
def search_events():
    events = manager.list_events(request.args.get("q", ""), request.args.get("category", ""))
    return jsonify({"events": events, "count": len(events)})


@app.get("/api/events")
def list_events():
    events = manager.list_events(request.args.get("q", ""), request.args.get("category", ""))
    categories = sorted({event["category"] for event in manager.list_events()})
    return jsonify({"events": events, "categories": categories, "count": len(events)})


@app.get("/api/events/<event_id>")
def event_details(event_id):
    try:
        return jsonify({"event": manager.get_event(event_id).to_dict()})
    except LookupError as error:
        return jsonify({"error": str(error)}), 404


@app.post("/api/bookings")
def create_booking():
    if not request.is_json:
        return jsonify({"error": "Send booking details as JSON."}), 415
    try:
        booking = manager.create_booking(request.get_json(silent=True))
        return jsonify({"message": "Your booking is confirmed.", "booking": booking}), 201
    except LookupError as error:
        return jsonify({"error": str(error)}), 404
    except (TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400


@app.get("/api/bookings")
def list_bookings():
    bookings = manager.list_bookings()
    return jsonify({"bookings": bookings, "count": len(bookings)})


@app.delete("/api/bookings/<booking_id>")
def cancel_booking(booking_id):
    try:
        booking = manager.cancel_booking(booking_id)
        return jsonify({"message": "Booking cancelled and seats restored.", "booking": booking})
    except LookupError as error:
        return jsonify({"error": str(error)}), 404
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@app.errorhandler(404)
def not_found(error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "API endpoint not found."}), 404
    return error.get_response()


if __name__ == "__main__":
    app.run(debug=True)
