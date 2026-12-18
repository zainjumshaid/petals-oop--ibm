from .event import Event


class EventRecord(Event):
    """One shared implementation of the abstract Event contract."""

    def event_type(self):
        return self.__class__.__name__
