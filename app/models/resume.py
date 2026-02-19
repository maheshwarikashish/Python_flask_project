from app.extensions import db
from datetime import datetime

class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer)
    skills_found = db.Column(db.String(500))
    missing_skills = db.Column(db.String(500))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)