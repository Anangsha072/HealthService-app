# HealthService App

**A full-stack Flask application that helps users find healthcare services, hospitals, doctors, nursing services, elder care, and diagnostic centers based on location. The app integrates a PostgreSQL database for user authentication and data storage, and uses the OpenStreetMap Overpass API for location-based service search**.
---

## Features

- **User Authentication**  
  - Register with email, password, and role.  
  - Secure password hashing using Werkzeug.  
  - Login with email and password verification.

- **Healthcare Service Search**  
  - Search for hospitals, doctors, elder care centers, nursing services, diagnostic centers, and emergency services.  
  - Specify location using latitude and longitude.  
  - Optional search radius parameter (default 5000 meters).  
  - Returns detailed information including name, location, contact info, and tags.

- **Database Integration**  
  - PostgreSQL hosted on Render.  
  - SQLAlchemy ORM for database operations.  
  - Flask-Migrate for database migrations.

- **API Endpoints**  
  - `POST /register` – Register a new user.  
  - `POST /login` – Authenticate an existing user.  
  - `GET /search?type=<service>&location=<lat,long>&radius=<meters>` – Search for healthcare services.

- **Frontend**  
  - Simple HTML page for interacting with the APIs.  
  - Displays search results fetched from the backend.

- **Security & Performance**  
  - CORS enabled for API access.  
  - Secret key stored securely via `.env`.

---

## Tech Stack

- **Backend:** Flask, SQLAlchemy, Flask-Migrate, Flask-CORS  
- **Database:** PostgreSQL  
- **APIs:** OpenStreetMap Overpass API  
- **Environment:** Python 3.12, `.env` configuration  
- **Deployment:** Render

---

## Get Stareted

Create a .env file in the root directory:

SECRET_KEY=your_secret_key

DATABASE_URL=postgresql://username:password@host:port/dbname

Run database migrations:

flask db init
flask db migrate -m "Initial migration"
flask db upgrade

Run the flask application (app.py):

flask run

Open your browser at http://localhost:5000

## API Usage

Register a User
POST /register with JSON body:

<img width="251" height="142" alt="image" src="https://github.com/user-attachments/assets/c9fd64c7-df44-4cf0-b55e-05069840810f" />



Login
POST /login with JSON body:

<img width="242" height="111" alt="image" src="https://github.com/user-attachments/assets/4e555f80-065a-430b-8954-c522aba3fd7b" />



Search Healthcare Services
GET /search?type=hospital&location=28.6139,77.2090&radius=5000

Response example:

<img width="257" height="302" alt="image" src="https://github.com/user-attachments/assets/81663c0b-fda8-4152-aa9b-1bc4b02afaa2" />



## Deployment:
Click on https://healthservice-app-13.onrender.com/ to get the live demo app

![Recording 2025-12-14 041627](https://github.com/user-attachments/assets/9c5131dd-c404-4256-9df5-42e2ac13765e)



