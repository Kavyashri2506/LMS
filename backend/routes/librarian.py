from flask import Blueprint

librarian = Blueprint('librarian', __name__)

@librarian.route('/dashboard')
def dashboard():
    return "Librarian Dashboard Stub"
