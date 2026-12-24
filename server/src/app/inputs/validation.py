from functools import wraps
from flask import request, jsonify
from .input_error import InputError

def validate(validators):
    def validate(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            data = request.get_json(silent=True)

            if not isinstance(data, dict):
                return jsonify({"error": InputError.InvalidType}), 400

            result, values = validate_input(validators, data)
            if not result: return jsonify(values), 400
 
            return f(*args, **(kwargs | values))
        return decorated
    return validate

def validate_input(validators, data):
    errors = {}; values = {}

    for field, validator in validators:
        error, value = validator.validate(data.get(field))
        if error != InputError.NoError:
            errors[field] = error
        else:
            values[field] = value
    
    return (False, errors) if len(errors) > 0 else (True, values)
