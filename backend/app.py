from flask import Flask, request, jsonify
from flask_cors import CORS
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import load_img, img_to_array
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import numpy as np
import os
import sqlite3

# --------------------------
# Initialize Flask App
# --------------------------
app = Flask(__name__)
CORS(app)  # Allow frontend to access backend

# Security setup
bcrypt = Bcrypt(app)
app.config['JWT_SECRET_KEY'] = 'super-secret-key'  # Change this to something unique and strong
jwt = JWTManager(app)

# --------------------------
# Load CNN Model
# --------------------------
model = load_model("soil_cnn_model_finetuned.h5")
img_height, img_width = 128, 128
class_labels = {0: 'Alluvial soil', 1: 'Black Soil', 2: 'Clay soil', 3: 'Red soil'}

# --------------------------
# Initialize SQLite Database
# --------------------------
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --------------------------
# Signup Route
# --------------------------
@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')

    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_pw))
        conn.commit()
        conn.close()
        return jsonify(message="User created successfully"), 201
    except sqlite3.IntegrityError:
        return jsonify(message="Username already exists"), 409

# --------------------------
# Login Route
# --------------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('SELECT password FROM users WHERE username = ?', (username,))
    row = c.fetchone()
    conn.close()

    if row and bcrypt.check_password_hash(row[0], password):
        token = create_access_token(identity=username)
        return jsonify(token=token), 200
    return jsonify(message="Invalid credentials"), 401

# --------------------------
# Protected Prediction Route
# --------------------------
@app.route("/predict", methods=["POST"])
@jwt_required()
def predict():
    current_user = get_jwt_identity()

    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files["image"]

    # Save temporarily
    os.makedirs("temp", exist_ok=True)
    file_path = os.path.join("temp", file.filename)
    file.save(file_path)

    # Process image
    img = load_img(file_path, target_size=(img_height, img_width))
    img_array = img_to_array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    # Predict
    preds = model.predict(img_array)
    class_index = np.argmax(preds, axis=1)[0]
    predicted_label = class_labels[class_index]

    # Clean up
    os.remove(file_path)

    return jsonify({
        "prediction": predicted_label,
        "user": current_user
    })

# --------------------------
# Run Flask Server
# --------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)


