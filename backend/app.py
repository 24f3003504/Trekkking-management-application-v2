from flask import Flask
from config import Config
from models import db
from flask_jwt_extended import JWTManager
from auth import auth_bp

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
jwt = JWTManager(app)
app.register_blueprint(auth_bp)


@app.route("/")
def index():
    return "Trekking Management API is running."


if __name__ == "__main__":
    app.run(debug=True)