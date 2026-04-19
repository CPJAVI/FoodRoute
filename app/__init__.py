from flask import Flask

def create_app():
    app = Flask(__name__)
    
    # Configurations can be added here
    app.config['MONGO_URI'] = 'your_mongodb_connection_string'

    # Importing and registering blueprints can be done here

    return app

app = create_app()