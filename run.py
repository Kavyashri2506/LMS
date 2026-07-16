from backend import create_app

app = create_app()

if __name__ == '__main__':
    # Running local development server
    app.run(debug=True, host='127.0.0.1', port=5000)
