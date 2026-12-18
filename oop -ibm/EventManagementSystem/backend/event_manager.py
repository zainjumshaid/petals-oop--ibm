"""Business rules for searching events and managing in-memory bookings."""

from threading import RLock

from .models.booking import Booking
from .models.payment import Payment
from .models.user import User


class EventManager:
    def __init__(self, events):
        # Aggregation: the manager stores references to event objects created elsewhere.
        self.__events = {event.event_id: event for event in events}
        self.__bookings = []
        self.__next_booking_number = 1
        self.__next_payment_number = 1
        self.__lock = RLock()

    def list_events(self, query="", category=""):
        query = str(query).strip().casefold()
        category = str(category).strip().casefold()
        matches = []
        for event in self.__events.values():
            if query and query not in event.name.casefold():
                continue
            if category and category != event.category.casefold():
                continue
            matches.append(event.to_dict())
        return matches

    def get_event(self, event_id):
        event = self.__events.get(str(event_id))
        if event is None:
            raise LookupError("Event not found.")
        return event

    def create_booking(self, data):
        if not isinstance(data, dict):
            raise ValueError("Booking details must be sent as JSON.")
        try:
            event_id = str(data.get("event_id", "")).strip()
            event = self.get_event(event_id)
            raw_tickets = data.get("tickets", 0)
            if isinstance(raw_tickets, bool):
                raise ValueError("Ticket quantity must be a whole number.")
            tickets = int(raw_tickets)
            if isinstance(raw_tickets, float) and not raw_tickets.is_integer():
                raise ValueError("Ticket quantity must be a whole number.")
        except (TypeError, ValueError) as error:
            raise ValueError("Choose a valid event and ticket quantity.") from error
        if tickets < 1 or tickets > 10:
            raise ValueError("Choose between 1 and 10 tickets.")

        # Encapsulation: the lock protects the seat check and update as one operation.
        with self.__lock:
            if event.available_seats < tickets:
                raise ValueError(f"Only {event.available_seats} seats are currently available.")
            user = User(data.get("name", ""), data.get("email", ""), data.get("phone", ""))
            total = round(event.ticket_price * tickets, 2)
            payment = Payment(f"P{self.__next_payment_number:04d}", total)
            booking = Booking(f"B{self.__next_booking_number:04d}", user, event, tickets, payment)
            event.available_seats -= tickets
            self.__bookings.append(booking)
            self.__next_booking_number += 1
            self.__next_payment_number += 1
            return booking.to_dict()

    def list_bookings(self):
        with self.__lock:
            return [booking.to_dict() for booking in self.__bookings]

    def cancel_booking(self, booking_id):
        with self.__lock:
            for booking in self.__bookings:
                if booking.booking_id == str(booking_id):
                    if booking.status == "Cancelled":
                        raise ValueError("This booking has already been cancelled.")
                    booking.cancel()
                    booking.event.available_seats += booking.tickets
                    return booking.to_dict()
        raise LookupError("Booking not found.")

    def __del__(self):
        # Python's garbage collector releases these in-memory objects. There are no
        # files, database connections, or other external resources to close.
        pass
