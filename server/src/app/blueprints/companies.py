from flask import Blueprint

from src.database.handlers import CompanyDataHandler
from ..utils import jsonify_objects

companies_bp = Blueprint("companies", __name__, url_prefix="/companies")


@companies_bp.get("")
def get_companies():
    return jsonify_objects(CompanyDataHandler.get_companies())
