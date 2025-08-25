from main import db, app

with app.app_context():
    db.drop_all()
    print("All tables dropped.")
    
    db.create_all()
    print("All tables created.")
