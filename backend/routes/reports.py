from flask import Blueprint

reports = Blueprint('reports', __name__)

@reports.route('/export')
def export():
    return "Reports Export Stub"
