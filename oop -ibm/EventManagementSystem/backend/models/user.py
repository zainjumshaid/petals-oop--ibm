class User:
    """Stores validated contact details for one customer."""

    def __init__(self, name, email, phone):
        self.name = name
        self.email = email
        self.phone = phone

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        value = str(value).strip()
        if len(value) < 2:
            raise ValueError("Please enter your full name.")
        self.__name = value

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        value = str(value).strip().lower()
        if "@" not in value or "." not in value.rsplit("@", 1)[-1]:
            raise ValueError("Please enter a valid email address.")
        self.__email = value

    @property
    def phone(self):
        return self.__phone

    @phone.setter
    def phone(self, value):
        value = str(value).strip()
        digits = "".join(character for character in value if character.isdigit())
        if len(digits) < 7 or len(digits) > 15:
            raise ValueError("Please enter a valid phone number.")
        self.__phone = value

    def to_dict(self):
        return {"name": self.name, "email": self.email, "phone": self.phone}
