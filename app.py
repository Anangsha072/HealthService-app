import os
from flask import Flask, request, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import requests
import traceback

# Load .env
load_dotenv()

# Base directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Fix Render's postgres:// bug
db_url = os.getenv("DATABASE_URL")
if db_url and db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

# App setup
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_secret')
app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)
CORS(app)

# -------------------- MODELS --------------------
class User(db.Model):
    __tablename__ = 'users'  # avoid reserved keyword 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), nullable=False)

class Hospital(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    services_offered = db.Column(db.String(200))
    insurance_coverage = db.Column(db.String(200))
    cost_details = db.Column(db.String(200))

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospital.id'), nullable=False)
    hospital = db.relationship('Hospital', backref=db.backref('doctors', lazy=True))
    contact_info = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    availability = db.Column(db.String(100))
    cost_details = db.Column(db.String(200))

# -------------------- INDEX PAGE --------------------
@app.route('/')
def index():
    index_path = os.path.join(BASE_DIR, 'index.html')
    return send_file(index_path)

# -------------------- REGISTER --------------------
@app.route('/register', methods=['POST'])
def register():
    data = request.json

    try:
        email = data.get('email')
        password = data.get('password')
        role = data.get('role')

        if not email or not password or not role:
            return jsonify({'error': 'All fields are required'}), 400

        print("DB URL:", app.config['SQLALCHEMY_DATABASE_URI'])  # DEBUG

        # Check if user exists in the DB we are connected to
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'User already exists'}), 400

        hashed_password = generate_password_hash(password)
        user = User(email=email, password=hashed_password, role=role)
        db.session.add(user)
        db.session.commit()

        return jsonify({'message': 'User registered successfully'}), 201

    except Exception as e:
        db.session.rollback()
        print("Register Exception:", str(e))  # DEBUG
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500


# -------------------- LOGIN --------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.json

    try:
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400

        print("DB URL:", app.config['SQLALCHEMY_DATABASE_URI'])  # DEBUG

        # Find user in the correct DB
        user = User.query.filter_by(email=email).first()

        if not user:
            return jsonify({'error': 'Invalid email or password'}), 401

        if not check_password_hash(user.password, password):
            return jsonify({'error': 'Invalid email or password'}), 401

        return jsonify({
            'message': 'Login successful',
            'user': {'email': user.email, 'role': user.role}
        }), 200

    except Exception as e:
        print("Login Exception:", str(e))  # DEBUG
        return jsonify({'error': f'Login failed: {str(e)}'}), 500


# -------------------- SEARCH API --------------------
@app.route('/search', methods=['GET'])
def search():
    service_type = request.args.get('type')
    location = request.args.get('location')
    radius = request.args.get('radius', 5000)

    if not location:
        return jsonify({'error': 'Location is required'}), 400

    try:
        latitude, longitude = map(float, location.split(','))
    except ValueError:
        return jsonify({'error': 'Location format must be: lat,long'}), 400

    categories = {
        'hospital': 'hospital',
        'doctor': 'doctor',
        'elder_care': 'nursing_home',
        'nurse_service': 'nursing_home',
        'diagnostic_center': 'clinic',
        'emergency': 'hospital'
    }

    if service_type not in categories:
        return jsonify({'error': 'Invalid service type'}), 400

    overpass_url = "http://overpass-api.de/api/interpreter"

    overpass_query = f"""
    [out:json];
    ( node["amenity"="{categories[service_type]}"](around:{radius},{latitude},{longitude});
      way["amenity"="{categories[service_type]}"](around:{radius},{latitude},{longitude});
      relation["amenity"="{categories[service_type]}"](around:{radius},{latitude},{longitude});
    );
    out body;
    >;
    out skel qt;
    """

    response = requests.get(overpass_url, params={'data': overpass_query})

    if response.status_code != 200:
        return jsonify({'error': 'Overpass API failed'}), 500

    places = response.json().get('elements', [])
    results = [
        {
            'id': p.get('id'),
            'lat': p.get('lat'),
            'lon': p.get('lon'),
            'tags': p.get('tags', {})
        }
        for p in places
    ]

    return jsonify(results)

# -------------------- RUN --------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # ensures tables exist on Postgres
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5000)))















