class Booking:
    """A booking aggregates a customer and references a shared event."""

    def __init__(self, booking_id, user, event, tickets, payment):
        self.__booking_id = str(booking_id)
        self.__user = user
        self.__event = event
        self.__tickets = int(tickets)
        self.__total_price = round(event.ticket_price * self.__tickets, 2)
        self.__status = "Confirmed"
        self.__payment = payment

    @property
    def booking_id(self):
        return self.__booking_id

    @property
    def user(self):
        return self.__user

    @property
    def event(self):
        return self.__event

    @property
    def tickets(self):
        return self.__tickets

    @property
    def total_price(self):
        return self.__total_price

    @property
    def status(self):
        return self.__status

    @property
    def payment(self):
        return self.__payment

    def cancel(self):
        self.__status = "Cancelled"
        self.__payment.cancel()

    def to_dict(self):
        return {
            "id": self.booking_id,
            "customer_name": self.user.name,
            "customer_email": self.user.email,
            "event_id": self.event.event_id,
            "event_name": self.event.name,
            "tickets": self.tickets,
            "total_price": self.total_price,
            "status": self.status,
            "payment": self.payment.to_dict(),
        }
