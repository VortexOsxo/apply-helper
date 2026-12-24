from functools import wraps

def on_exception(status_code = 400):
    def middleware(func):
        @wraps(func)
        def decorated(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except:
                return "", status_code
        return decorated
    return middleware