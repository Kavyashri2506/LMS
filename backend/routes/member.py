from flask import Blueprint

member = Blueprint('member', __name__)

@member.route('/dashboard')
def dashboard():
    return "Member Dashboard Stub"
