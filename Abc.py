from flask import Flask, jsonify, request
from pymongo import MongoClient
import pandas as pd
import numpy as np
import pickle
import os

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

app = Flask(_name_)

# MongoDB setup
client = MongoClient('mongodb://localhost:27017/')
db = client['EnergyDB']
data_col = db['EnergyData']
metrics_col = db['ModelMetrics']
prediction_col = db['Predictions']

@app.route('/')
def home():
    return jsonify({"message": "🏠 Welcome to Residential Energy Flask API (Linear Regression)!"})

@app.route('/upload_csv', methods=['POST'])
def upload_csv():
    file = request.files.get('file')
    if not file:
        return jsonify({"error": "No file uploaded"}), 400

    df = pd.read_csv(file, parse_dates=[['Date', 'Time']])
    df.set_index('Date_Time', inplace=True)
    df['hour'] = df.index.hour

    df_records = df.reset_index().to_dict(orient='records')
    data_col.delete_many({})
    data_col.insert_many(df_records)

    df.to_csv("energy_data.csv")

    return jsonify({"message": "CSV uploaded and stored in MongoDB", "records": len(df_records)})

@app.route('/getData', methods=['GET'])
def get_all_data():
    result = []
    for doc in data_col.find():
        doc['_id'] = str(doc['_id'])
        result.append(doc)
    return jsonify(result)

@app.route('/train', methods=['GET'])
def train_model():
    filepath = "energy_data.csv"
    if not os.path.exists(filepath):
        return jsonify({"error": "No CSV uploaded"}), 400

    df = pd.read_csv(filepath, parse_dates=['Date_Time'])
    df.set_index('Date_Time', inplace=True)
    df['hour'] = df.index.hour

    # Remove outliers
    q_low = df['Global_active_power'].quantile(0.01)
    q_hi = df['Global_active_power'].quantile(0.99)
    df = df[(df['Global_active_power'] > q_low) & (df['Global_active_power'] < q_hi)]

    target = 'Global_active_power'
    X = df.drop(columns=[target])
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = LinearRegression()
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    accuracy = r2 * 100

    metrics_col.delete_many({})
    metrics_col.insert_one({
        "model": "Linear Regression",
        "mse": mse,
        "r2_score": r2,
        "accuracy_percent": accuracy
    })

    with open("energy_model.pkl", "wb") as f:
        pickle.dump(model, f)

    return jsonify({
        "message": "Linear Regression model trained successfully",
        "mse": round(mse, 4),
        "r2_score": round(r2, 4),
        "accuracy_percent": round(accuracy, 2)
    })

@app.route('/getModelData', methods=['GET'])
def get_model_metrics():
    result = []
    for doc in metrics_col.find():
        doc['_id'] = str(doc['_id'])
        result.append(doc)
    return jsonify(result)

@app.route('/predict', methods=['POST'])
def predict_energy():
    input_data = request.get_json()
    expected = ['Global_reactive_power', 'Voltage', 'Global_intensity',
                'Sub_metering_1', 'Sub_metering_2', 'Sub_metering_3', 'hour']

    if not all(field in input_data for field in expected):
        return jsonify({"error": f"Missing fields. Required: {expected}"}), 400

    features = np.array([[input_data[field] for field in expected]])

    if not os.path.exists("energy_model.pkl"):
        return jsonify({"error": "Model not trained"}), 500

    model = pickle.load(open("energy_model.pkl", "rb"))
    prediction = float(model.predict(features)[0])

    mongo_data = input_data.copy()
    mongo_data['predicted_Global_active_power'] = round(prediction, 3)
    inserted = prediction_col.insert_one(mongo_data)

    return jsonify({
        "prediction": round(prediction, 3),
        "mongo_id": str(inserted.inserted_id),
        "input": input_data
    })

@app.route('/predictions', methods=['GET'])
def get_predictions():
    result = []
    for doc in prediction_col.find():
        doc['_id'] = str(doc['_id'])
        result.append(doc)
    return jsonify(result)

if _name_ == '_main_':
    app.run(debug=True)