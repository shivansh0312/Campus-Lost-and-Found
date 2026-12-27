from flask import Flask, request, jsonify, session
from database import create_tables, get_connection
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Secret key for sessions (development only)
app.secret_key = "campus_lost_found_dev_key"

# Create database tables
create_tables()


# Home Route
@app.route('/')
def home():
    return jsonify({
        "message": "Welcome to Campus Lost and Found Platform",
        "status": "Backend Running Successfully"
    })


# Registration Route
@app.route('/api/register', methods=['POST'])
def register():

    data = request.get_json(silent=True) or request.form

    full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not full_name or not email or not password:
        return jsonify({
            "message": "All fields are required"
        }), 400

    if len(password) < 8:
        return jsonify({
            "message": "Password must be at least 8 characters"
        }), 400

    password_hash = generate_password_hash(password)

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO users (full_name, email, password_hash)
            VALUES (?, ?, ?)
        """, (full_name, email, password_hash))

        conn.commit()

        return jsonify({
            "message": "Registration successful!"
        }), 201

    except Exception as e:

        if "UNIQUE constraint failed" in str(e):
            return jsonify({
                "message": "Email already registered"
            }), 409

        return jsonify({
            "message": "Registration failed"
        }), 500

    finally:
        conn.close()


# Login Route
@app.route('/api/login', methods=['POST'])
def login():

    data = request.get_json(silent=True) or request.form

    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({
            "message": "Email and password are required"
        }), 400

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    )

    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user[3], password):

        session.clear()
        session['user_id'] = user[0]
        session['user_name'] = user[1]

        return jsonify({
            "message": "Login successful!",
            "user": {
                "id": user[0],
                "name": user[1],
                "email": user[2]
            }
        })

    return jsonify({
        "message": "Invalid email or password"
    }), 401


# Dashboard Route
@app.route('/api/dashboard')
def dashboard():

    if 'user_id' not in session:
        return jsonify({
            "message": "Please login first"
        }), 401

    return jsonify({
        "message": "Welcome to your Dashboard",
        "user": session['user_name']
    })


# Logout Route
@app.route('/api/logout', methods=['POST'])
def logout():

    session.clear()

    return jsonify({
        "message": "Logout successful!"
    })


if __name__ == '__main__':
    app.run(debug=True)