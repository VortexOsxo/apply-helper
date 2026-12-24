from enum import Enum

class InputError(Enum):
    UnknownError = -1
    NoError = 0
    RequiredField = 1
    InvalidFormat = 2
    InvalidValue = 3
    NotFound = 4
    MustBeUnique = 5
    InvalidType = 6
    MaxLengthExceeded = 7
    MinLengthExceeded = 8
    OutOfRange = 9
