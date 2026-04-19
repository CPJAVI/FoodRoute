from flask import Flask
from app.routes import configure_routes
import os

app = Flask(
    __name__,
    static_folder=os.path.join("app", "static"),
    template_folder=os.path.join("app", "templates")
)

configure_routes(app)

if __name__ == "__main__":
    app.run(debug=True)
