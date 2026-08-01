from app import app
from models import db, User

with app.app_context():
    db.create_all()

    admin = User.query.filter_by(role="admin").first()
    if admin is None:
        admin = User(name="Sakshi", email="sakshi@admin.com", role="admin")
        admin.set_password("sakshi25")  
        db.session.add(admin)
        db.session.commit()
        print("Admin created")
    else:
        print("Admin already exists, skipping.")