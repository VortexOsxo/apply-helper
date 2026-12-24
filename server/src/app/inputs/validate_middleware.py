from abc import ABC, abstractmethod
from datetime import timedelta, datetime
from decimal import Decimal
import re
from typing import get_args

from .input_error import InputError


class InputValidator(ABC):
    @abstractmethod
    def validate(self, value):
        pass


class OptionalInputValidator(InputValidator):
    def __init__(self, validator):
        self.validator = validator

    def validate(self, value):
        if value is None:
            return InputError.NoError, None
        return self.validator.validate(value)


class StringValidator(InputValidator):
    def __init__(self, min_length=0, max_length=float("inf"), allow_empty=False):
        self.min_length = min_length
        self.max_length = max_length
        self.allow_empty = allow_empty

    def validate(self, value) -> InputError:
        if value is None:
            return InputError.RequiredField, None
        if not isinstance(value, str):
            return InputError.InvalidType, None

        if value.strip() == "" and not self.allow_empty:
            return InputError.RequiredField, None

        if len(value) > self.max_length:
            return InputError.MaxLengthExceeded, None
        if len(value) < self.min_length:
            return InputError.MinLengthExceeded, None

        return InputError.NoError, value


class StringDurationValidator(StringValidator):
    def __init__(self, min=None, max=None):
        super().__init__(max_length=128)
        self.min = min
        self.max = max
        self.pattern = re.compile(r"([0-9]+(?:\.[0-9]{1,6})?) seconds")

    def validate(self, value) -> InputError:
        error, value = super().validate(value)
        if error != InputError.NoError:
            return error, value

        match = self.pattern.fullmatch(value)
        if match is None:
            return InputError.InvalidFormat, None

        length = Decimal(match.group(1))
        if self.max is not None and length > self.max:
            return InputError.OutOfRange, None
        if self.min is not None and length < self.min:
            return InputError.OutOfRange, None

        try:
            duration = timedelta(microseconds=int(length * 1_000_000))
        except OverflowError:
            return InputError.OutOfRange, None

        return InputError.NoError, duration


class BooleanValidator(InputValidator):
    def validate(self, value):
        if not isinstance(value, bool):
            return InputError.InvalidType, None
        return InputError.NoError, value


class IntValidator(InputValidator):
    def __init__(self, min_value=None, max_value=None):
        self.min_value = min_value
        self.max_value = max_value

    def validate(self, value):
        if value is None:
            return InputError.RequiredField, None
        if not isinstance(value, int) or isinstance(value, bool):
            return InputError.InvalidType, None
        if self.min_value is not None and value < self.min_value:
            return InputError.OutOfRange, None
        if self.max_value is not None and value > self.max_value:
            return InputError.OutOfRange, None
        return InputError.NoError, value


class EmailValidator(StringValidator):
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

    def __init__(self):
        super().__init__(max_length=512)

    def validate(self, value) -> InputError:
        error, value = super().validate(value)
        if error != InputError.NoError:
            return error, value

        if re.match(self.email_regex, value) is None:
            return InputError.InvalidFormat, None
        return InputError.NoError, value


class PasswordValidator(StringValidator):
    password_regex = r"^(?=.*[A-Za-z])(?=.*\d)(?=.*[^\w\s])\S+$"

    def __init__(self):
        super().__init__(min_length=8, max_length=100)

    def validate(self, value) -> InputError:
        error, value = super().validate(value)
        if error != InputError.NoError:
            return error, value

        if re.match(self.password_regex, value) is None:
            return InputError.InvalidFormat, None
        return InputError.NoError, value


class TimestampValidator(InputValidator):
    def validate(self, value):
        if value is None:
            return InputError.RequiredField, None

        try:
            time = datetime.fromisoformat(value)
        except:
            return InputError.InvalidFormat, None

        if time is None or time.tzinfo is None:
            return InputError.InvalidFormat, None

        if time.utcoffset() != timedelta(0):
            return InputError.InvalidFormat, None

        return InputError.NoError, time


class LiteralValidator(InputValidator):
    def __init__(self, literal):
        self.allowed_values = get_args(literal)

    def validate(self, value) -> InputError:
        if value is None or value == "":
            return InputError.RequiredField, None
        if not isinstance(value, str):
            return InputError.InvalidType, None

        if value in self.allowed_values:
            return InputError.NoError, value
        return InputError.InvalidValue, None


class EmptyValidator(InputValidator):
    def validate(self, value) -> InputError:
        return InputError.NoError, value


class ListValidator(InputValidator):
    def __init__(self, can_be_empty=True, element_validator=None):
        self.can_be_empty = can_be_empty
        self.element_validator = element_validator

    def validate(self, list) -> InputError:
        if not isinstance(list, list):
            return InputError.InvalidType, None

        if not self.can_be_empty and len(list) == 0:
            return InputError.MinLengthExceeded, None

        values = []
        if self.element_validator is not None:
            for element in list:
                error, list = self.element_validator.validate(element)
                if error != InputError.NoError:
                    return error, None
                values.append(list)
        else:
            values = list
        return InputError.NoError, values
