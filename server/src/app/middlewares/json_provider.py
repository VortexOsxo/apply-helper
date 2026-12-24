from enum import Enum
from flask.json.provider import DefaultJSONProvider


class JSONProvider(DefaultJSONProvider):
    def default(self, obj):
        if isinstance(obj, Enum):
            return obj.value
        if hasattr(obj, "to_dict"):
            return super().default(obj.to_dict())
        return super().default(obj)
