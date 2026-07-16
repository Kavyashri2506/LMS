from flask import Blueprint

catalog = Blueprint('catalog', __name__)

@catalog.route('/search')
def search():
    return "Catalog Search Stub"
