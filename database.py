from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mdvp_fo = db.Column(db.Float, nullable=False)
    mdvp_fhi = db.Column(db.Float, nullable=False)
    mdvp_flo = db.Column(db.Float, nullable=False)
    mdvp_jitter_percent = db.Column(db.Float, nullable=False)
    mdvp_jitter_abs = db.Column(db.Float, nullable=False)
    mdvp_rap = db.Column(db.Float, nullable=False)
    mdvp_ppq = db.Column(db.Float, nullable=False)
    jitter_ddp = db.Column(db.Float, nullable=False)
    mdvp_shimmer = db.Column(db.Float, nullable=False)
    mdvp_shimmer_db = db.Column(db.Float, nullable=False)
    shimmer_apq3 = db.Column(db.Float, nullable=False)
    shimmer_apq5 = db.Column(db.Float, nullable=False)
    mdvp_apq = db.Column(db.Float, nullable=False)
    shimmer_dda = db.Column(db.Float, nullable=False)
    nhr = db.Column(db.Float, nullable=False)
    hnr = db.Column(db.Float, nullable=False)
    rpde = db.Column(db.Float, nullable=False)
    dfa = db.Column(db.Float, nullable=False)
    spread1 = db.Column(db.Float, nullable=False)
    spread2 = db.Column(db.Float, nullable=False)
    d2 = db.Column(db.Float, nullable=False)
    ppe = db.Column(db.Float, nullable=False)
    prediction_result = db.Column(db.String(50), nullable=False)
    prediction_confidence = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    patient_name = db.Column(db.String(100))
    patient_age = db.Column(db.Integer)
    patient_gender = db.Column(db.String(10))
    
    def to_dict(self):
        return {
            'id': self.id,
            'prediction_result': self.prediction_result,
            'confidence': self.prediction_confidence,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'patient_name': self.patient_name,
            'patient_age': self.patient_age,
            'patient_gender': self.patient_gender
        }