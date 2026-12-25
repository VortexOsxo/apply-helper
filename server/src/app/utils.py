from flask import jsonify

def jsonify_objects(objects, status_code=200):
    return jsonify([obj.to_dict() for obj in objects]), status_code

def jsonify_object(object, status_code=200):
    if object is None:
        return "", 404
    return jsonify(object.to_dict()), status_code