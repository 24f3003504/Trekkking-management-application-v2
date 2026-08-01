import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

# SQLite needs this folder to already exist before it can create the .db file in it.
os.makedirs(INSTANCE_DIR, exist_ok=True)


class Config:
    SECRET_KEY = "dev-secret-key-change-later"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(INSTANCE_DIR, 'trekking.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False