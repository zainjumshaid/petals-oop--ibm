from abc import ABC, abstractmethod


class Event(ABC):
    """Abstract base class containing shared event data and validation."""

    def __init__(self, event_id, name, category, date, time, location, ticket_price, available_seats, image_url):
        self.__event_id = str(event_id)
        self.name = name
        self.category = category
        self.date = date
        self.time = time
        self.location = location
        self.ticket_price = ticket_price
        self.available_seats = available_seats
        self.image_url = image_url

    @abstractmethod
    def event_type(self):
        """Implemented once by EventRecord so concrete event types stay simple."""
        raise NotImplementedError

    @property
    def event_id(self):
        return self.__event_id

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        value = str(value).strip()
        if not value:
            raise ValueError("Event name cannot be empty.")
        self.__name = value

    @property
    def category(self):
        return self.__category

    @category.setter
    def category(self, value):
        value = str(value).strip()
        if not value:
            raise ValueError("Event category cannot be empty.")
        self.__category = value

    @property
    def date(self):
        return self.__date

    @date.setter
    def date(self, value):
        self.__date = str(value).strip()

    @property
    def time(self):
        return self.__time

    @time.setter
    def time(self, value):
        self.__time = str(value).strip()

    @property
    def location(self):
        return self.__location

    @location.setter
    def location(self, value):
        value = str(value).strip()
        if not value:
            raise ValueError("Event location cannot be empty.")
        self.__location = value

    @property
    def ticket_price(self):
        return self.__ticket_price

    @ticket_price.setter
    def ticket_price(self, value):
        value = float(value)
        if value < 0:
            raise ValueError("Ticket price cannot be negative.")
        self.__ticket_price = round(value, 2)

    @property
    def available_seats(self):
        return self.__available_seats

    @available_seats.setter
    def available_seats(self, value):
        value = int(value)
        if value < 0:
            raise ValueError("Available seats cannot be negative.")
        self.__available_seats = value

    @property
    def image_url(self):
        return self.__image_url

    @image_url.setter
    def image_url(self, value):
        self.__image_url = str(value).strip()

    def to_dict(self):
        return {
            "id": self.event_id,
            "name": self.name,
            "category": self.category,
            "date": self.date,
            "time": self.time,
            "location": self.location,
            "ticket_price": self.ticket_price,
            "available_seats": self.available_seats,
            "image_url": self.image_url,
            "event_type": self.event_type(),
        }
