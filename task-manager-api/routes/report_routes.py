from controllers import reports
from flask import Blueprint

report_bp = Blueprint("reports", __name__)
report_bp.get("/reports/summary")(reports.summary)
report_bp.get("/reports/user/<int:user_id>")(reports.by_user)
