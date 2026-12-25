from flask import Blueprint

from src.database.handlers import JobPostingDataHandler, CompanyDataHandler

from ..inputs import validate, validators
from ..utils import jsonify_objects, jsonify_object

job_postings_bp = Blueprint("job_postings", __name__, url_prefix="/job-postings")


@job_postings_bp.get("")
def get_job_postings():
    return jsonify_objects(JobPostingDataHandler.get_job_postings())


@job_postings_bp.get("/<int:posting_id>")
def get_job_posting(posting_id):
    return jsonify_object(JobPostingDataHandler.get_job_posting(posting_id))


@job_postings_bp.post("")
@validate({
    ("company_name", validators.StringValidator()),
    ("description", validators.StringValidator()),
    ("role", validators.StringValidator()),
    ("source_link", validators.StringValidator()),
    ("salary_range", validators.OptionalInputValidator(validators.StringValidator())),
})
def create_job_posting(company_name, description, role, source_link, salary_range):
    company = CompanyDataHandler.create_company_if_not_exists(company_name)
    posting = JobPostingDataHandler.create_job_posting(
        company.id, description, role, source_link, salary_range
    )
    return jsonify_object(posting, status_code=201)
