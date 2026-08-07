from flask import Flask
from config import Config
from models import db
from extensions import cache
from flask_jwt_extended import JWTManager
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.staff import staff_bp
from routes.trekker import trekker_bp

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
cache.init_app(app)
jwt = JWTManager(app)
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(staff_bp)
app.register_blueprint(trekker_bp)

@app.route("/")
def index():
    return "Trekking Management API is running."


if __name__ == "__main__":
    app.run(debug=True)