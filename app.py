import numpy as np
import pickle
from flask import Flask, render_template, request, jsonify
from database import db, Prediction
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///predictions.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'

db.init_app(app)

# Load the trained model and scaler
with open('parkinson_model.pkl', 'rb') as f:
    svc_model = pickle.load(f)

with open('scaler.pkl', 'rb') as f:
    scaler = pickle.load(f)

# Feature names based on your dataset
feature_names = [
    'MDVP:Fo(Hz)', 'MDVP:Fhi(Hz)', 'MDVP:Flo(Hz)', 'MDVP:Jitter(%)',
    'MDVP:Jitter(Abs)', 'MDVP:RAP', 'MDVP:PPQ', 'Jitter:DDP',
    'MDVP:Shimmer', 'MDVP:Shimmer(dB)', 'Shimmer:APQ3', 'Shimmer:APQ5',
    'MDVP:APQ', 'Shimmer:DDA', 'NHR', 'HNR', 'RPDE', 'DFA',
    'spread1', 'spread2', 'D2', 'PPE'
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    # Get statistics
    total_predictions = Prediction.query.count()
    positive_cases = Prediction.query.filter_by(prediction_result='Parkinson Detected').count()
    negative_cases = Prediction.query.filter_by(prediction_result='No Parkinson').count()
    
    # Get recent predictions
    recent_predictions = Prediction.query.order_by(Prediction.timestamp.desc()).limit(10).all()
    
    return render_template('dashboard.html',
                         total_predictions=total_predictions,
                         positive_cases=positive_cases,
                         negative_cases=negative_cases,
                         recent_predictions=recent_predictions)

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'POST':
        try:
            # Get form data
            features = []
            for feature in feature_names:
                features.append(float(request.form.get(feature, 0)))
            
            patient_name = request.form.get('patient_name', '')
            patient_age = request.form.get('patient_age', '')
            patient_gender = request.form.get('patient_gender', '')
            
            # Convert to numpy array and scale
            features_array = np.array(features).reshape(1, -1)
            scaled_features = scaler.transform(features_array)
            
            # Make prediction
            prediction = svc_model.predict(scaled_features)[0]
            probabilities = svc_model.predict_proba(scaled_features)[0]
            
            # Get confidence
            confidence = max(probabilities) * 100
            
            # Determine result
            result = "Parkinson Detected" if prediction == 1 else "No Parkinson"
            
            # Save to database
            prediction_record = Prediction(
                mdvp_fo=features[0],
                mdvp_fhi=features[1],
                mdvp_flo=features[2],
                mdvp_jitter_percent=features[3],
                mdvp_jitter_abs=features[4],
                mdvp_rap=features[5],
                mdvp_ppq=features[6],
                jitter_ddp=features[7],
                mdvp_shimmer=features[8],
                mdvp_shimmer_db=features[9],
                shimmer_apq3=features[10],
                shimmer_apq5=features[11],
                mdvp_apq=features[12],
                shimmer_dda=features[13],
                nhr=features[14],
                hnr=features[15],
                rpde=features[16],
                dfa=features[17],
                spread1=features[18],
                spread2=features[19],
                d2=features[20],
                ppe=features[21],
                prediction_result=result,
                prediction_confidence=confidence,
                patient_name=patient_name if patient_name else None,
                patient_age=int(patient_age) if patient_age else None,
                patient_gender=patient_gender if patient_gender else None
            )
            
            db.session.add(prediction_record)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'prediction': result,
                'confidence': f"{confidence:.2f}%",
                'probabilities': {
                    'parkinson': f"{probabilities[1]*100:.2f}%" if len(probabilities) > 1 else "0%",
                    'no_parkinson': f"{probabilities[0]*100:.2f}%"
                },
                'record_id': prediction_record.id
            })
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    return render_template('predict.html', feature_names=feature_names)

@app.route('/history')
def history():
    predictions = Prediction.query.order_by(Prediction.timestamp.desc()).all()
    return render_template('history.html', predictions=predictions)

@app.route('/api/predictions')
def get_predictions():
    predictions = Prediction.query.order_by(Prediction.timestamp.desc()).all()
    return jsonify([p.to_dict() for p in predictions])

@app.route('/api/predictions/<int:id>', methods=['DELETE'])
def delete_prediction(id):
    try:
        prediction = Prediction.query.get_or_404(id)
        db.session.delete(prediction)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/stats')
def get_stats():
    total = Prediction.query.count()
    positive = Prediction.query.filter_by(prediction_result='Parkinson Detected').count()
    negative = Prediction.query.filter_by(prediction_result='No Parkinson').count()
    
    return jsonify({
        'total': total,
        'positive': positive,
        'negative': negative,
        'positive_percentage': f"{(positive/total*100):.1f}" if total > 0 else "0",
        'negative_percentage': f"{(negative/total*100):.1f}" if total > 0 else "0"
    })

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)