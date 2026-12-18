class Payment:
    """In-memory payment record; this demo does not charge real money."""

    def __init__(self, payment_id, amount, status="Confirmed"):
        self.__payment_id = str(payment_id)
        self.__amount = round(float(amount), 2)
        self.__status = status

    @property
    def payment_id(self):
        return self.__payment_id

    @property
    def amount(self):
        return self.__amount

    @property
    def status(self):
        return self.__status

    def cancel(self):
        self.__status = "Refunded"

    def to_dict(self):
        return {"payment_id": self.payment_id, "amount": self.amount, "status": self.status}
