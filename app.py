# from flask import Flask, request, jsonify, session
# import os
# import uuid
# from werkzeug.utils import secure_filename
# from database import create_tables, get_connection
# from werkzeug.security import generate_password_hash, check_password_hash

# app = Flask(__name__)

# # Secret key for sessions (development only)
# app.secret_key = "campus_lost_found_dev_key"

# # Create database tables
# create_tables()
# # Image Upload Configuration
# UPLOAD_FOLDER = 'static/uploads'

# ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

# os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# def allowed_file(filename):
#     return (
#         '.' in filename and
#         filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
#     )

# # Home Route
# @app.route('/')
# def home():
#     return jsonify({
#         "message": "Welcome to Campus Lost and Found Platform",
#         "status": "Backend Running Successfully"
#     })


# # Registration Route
# @app.route('/api/register', methods=['POST'])
# def register():

#     data = request.get_json(silent=True) or request.form

#     full_name = data.get('full_name', '').strip()
#     email = data.get('email', '').strip().lower()
#     password = data.get('password', '')

#     if not full_name or not email or not password:
#         return jsonify({
#             "message": "All fields are required"
#         }), 400

#     if len(password) < 8:
#         return jsonify({
#             "message": "Password must be at least 8 characters"
#         }), 400

#     password_hash = generate_password_hash(password)

#     conn = get_connection()
#     cursor = conn.cursor()

#     try:

#         cursor.execute("""
#             INSERT INTO users (full_name, email, password_hash)
#             VALUES (?, ?, ?)
#         """, (full_name, email, password_hash))

#         conn.commit()

#         return jsonify({
#             "message": "Registration successful!"
#         }), 201

#     except Exception as e:

#         if "UNIQUE constraint failed" in str(e):
#             return jsonify({
#                 "message": "Email already registered"
#             }), 409

#         return jsonify({
#             "message": "Registration failed"
#         }), 500

#     finally:
#         conn.close()


# # Login Route
# @app.route('/api/login', methods=['POST'])
# def login():

#     data = request.get_json(silent=True) or request.form

#     email = data.get('email', '').strip().lower()
#     password = data.get('password', '')

#     if not email or not password:
#         return jsonify({
#             "message": "Email and password are required"
#         }), 400

#     conn = get_connection()
#     cursor = conn.cursor()

#     cursor.execute(
#         "SELECT * FROM users WHERE email = ?",
#         (email,)
#     )

#     user = cursor.fetchone()
#     conn.close()

#     if user and check_password_hash(user[3], password):

#         session.clear()
#         session['user_id'] = user[0]
#         session['user_name'] = user[1]

#         return jsonify({
#             "message": "Login successful!",
#             "user": {
#                 "id": user[0],
#                 "name": user[1],
#                 "email": user[2]
#             }
#         })

#     return jsonify({
#         "message": "Invalid email or password"
#     }), 401


# # Dashboard Route
# @app.route('/api/dashboard')
# def dashboard():

#     if 'user_id' not in session:
#         return jsonify({
#             "message": "Please login first"
#         }), 401

#     return jsonify({
#         "message": "Welcome to your Dashboard",
#         "user": session['user_name']
#     })


# # Logout Route
# @app.route('/api/logout', methods=['POST'])
# def logout():

#     session.clear()

#     return jsonify({
#         "message": "Logout successful!"
#     })

# # Add Lost or Found Item with Image Upload
# @app.route('/api/items', methods=['POST'])
# def add_item():

#     if 'user_id' not in session:
#         return jsonify({"message": "Please login first"}), 401

#     # JSON aur Form Data dono support
#     if request.is_json:
#         data = request.get_json(silent=True) or {}
#     else:
#         data = request.form

#     item_name = data.get('item_name', '').strip()
#     description = data.get('description', '').strip()
#     category = data.get('category', '').strip()
#     location = data.get('location', '').strip()
#     item_date = data.get('item_date', '')
#     item_type = data.get('item_type', '').strip().lower()

#     if not item_name or not item_type:
#         return jsonify({"message": "Item name and type are required"}), 400

#     if item_type not in ['lost', 'found']:
#         return jsonify({"message": "Type must be lost or found"}), 400

#     image_filename = None

#     # Image Upload
#     if 'image' in request.files:
#         file = request.files['image']

#         if file and file.filename:
#             if not allowed_file(file.filename):
#                 return jsonify({
#                     "message": "Only PNG, JPG, JPEG and GIF images are allowed"
#                 }), 400

#             original_name = secure_filename(file.filename)
#             extension = original_name.rsplit('.', 1)[1].lower()

#             image_filename = str(uuid.uuid4()) + '.' + extension

#             file.save(
#                 os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
#             )

#     conn = get_connection()
#     cursor = conn.cursor()

#     try:
#         cursor.execute("""
#             INSERT INTO items
#             (user_id, item_name, description, category, location,
#              item_date, item_type, image_filename)
#             VALUES (?, ?, ?, ?, ?, ?, ?, ?)
#         """, (
#             session['user_id'],
#             item_name,
#             description,
#             category,
#             location,
#             item_date,
#             item_type,
#             image_filename
#         ))

#         conn.commit()

#         return jsonify({
#             "message": item_type.capitalize() + " item added successfully!",
#             "image": image_filename
#         }), 201

#     finally:
#         conn.close()

# # Get All Lost and Found Items
# @app.route('/api/items', methods=['GET'])
# def get_items():

#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("""
#     SELECT id, item_name, description, category,
#            location, item_date, item_type, image_filename
#     FROM items
#     WHERE status = 'active'
#     ORDER BY id DESC
# """)

#     items = cursor.fetchall()
#     conn.close()

#     item_list = []

#     for item in items:
#         item_list.append({
#             "id": item[0],
#             "item_name": item[1],
#             "description": item[2],
#             "category": item[3],
#             "location": item[4],
#             "item_date": item[5],
#             "item_type": item[6],
#             "image": item[7]
#         })

#     return jsonify(item_list
#                    )
# # Search Lost and Found Items
# @app.route('/api/items/search', methods=['GET'])
# def search_items():

#     keyword = request.args.get('q', '').strip()
#     item_type = request.args.get('type', '').strip().lower()

#     conn = get_connection()
#     cursor = conn.cursor()

#     query = """
#         SELECT id, item_name, description, category,
#                location, item_date, item_type
#         FROM items
#         WHERE status = 'active'
#     """

#     params = []

#     if keyword:
#         query += """
#             AND (
#                 item_name LIKE ?
#                 OR description LIKE ?
#                 OR category LIKE ?
#                 OR location LIKE ?
#             )
#         """
#         search_keyword = f"%{keyword}%"
#         params.extend([search_keyword] * 4)

#     if item_type in ['lost', 'found']:
#         query += " AND item_type = ?"
#         params.append(item_type)

#     query += " ORDER BY id DESC"

#     cursor.execute(query, params)
#     items = cursor.fetchall()
#     conn.close()

#     result = []

#     for item in items:
#         result.append({
#             "id": item[0],
#             "item_name": item[1],
#             "description": item[2],
#             "category": item[3],
#             "location": item[4],
#             "item_date": item[5],
#             "item_type": item[6]
#         })

#     return jsonify(result)
#  # Submit Claim Request
# @app.route('/api/items/<int:item_id>/claim', methods=['POST'])
# def submit_claim(item_id):

#     if 'user_id' not in session:
#         return jsonify({"message": "Please login first"}), 401

#     data = request.get_json(silent=True) or {}
#     message = data.get('message', '').strip()

#     conn = get_connection()
#     cursor = conn.cursor()

#     try:
#         cursor.execute(
#             "SELECT user_id, item_type, status FROM items WHERE id = ?",
#             (item_id,)
#         )
#         item = cursor.fetchone()

#         if not item or item[2] != 'active':
#             return jsonify({"message": "Item not found"}), 404

#         if item[1] != 'found':
#             return jsonify({"message": "Only found items can be claimed"}), 400

#         if item[0] == session['user_id']:
#             return jsonify({"message": "You cannot claim your own item"}), 400

#         cursor.execute("""
#             INSERT INTO claims (item_id, claimant_id, message)
#             VALUES (?, ?, ?)
#         """, (item_id, session['user_id'], message))

#         conn.commit()

#         return jsonify({
#             "message": "Claim request submitted successfully!",
#             "claim_id": cursor.lastrowid
#         }), 201

#     except Exception as e:
#         if "UNIQUE constraint failed" in str(e):
#             return jsonify({
#                 "message": "You have already claimed this item"
#             }), 409

#         return jsonify({"message": "Claim request failed"}), 500

#     finally:
#         conn.close()


# # View My Claim Requests
# @app.route('/api/my-claims', methods=['GET'])
# def my_claims():

#     if 'user_id' not in session:
#         return jsonify({"message": "Please login first"}), 401

#     conn = get_connection()
#     cursor = conn.cursor()

#     cursor.execute("""
#         SELECT claims.id, items.item_name, claims.message,
#                claims.status, claims.created_at
#         FROM claims
#         JOIN items ON claims.item_id = items.id
#         WHERE claims.claimant_id = ?
#         ORDER BY claims.id DESC
#     """, (session['user_id'],))

#     claims = cursor.fetchall()
#     conn.close()

#     result = []

#     for claim in claims:
#         result.append({
#             "claim_id": claim[0],
#             "item_name": claim[1],
#             "message": claim[2],
#             "status": claim[3],
#             "created_at": claim[4]
#         })

#     return jsonify(result)
#  # View Claims Received by Item Owner
# @app.route('/api/received-claims', methods=['GET'])
# def received_claims():

#     if 'user_id' not in session:
#         return jsonify({"message": "Please login first"}), 401

#     conn = get_connection()
#     cursor = conn.cursor()

#     cursor.execute("""
#         SELECT claims.id, items.item_name, users.full_name,
#                claims.message, claims.status, claims.created_at
#         FROM claims
#         JOIN items ON claims.item_id = items.id
#         JOIN users ON claims.claimant_id = users.id
#         WHERE items.user_id = ?
#         ORDER BY claims.id DESC
#     """, (session['user_id'],))

#     claims = cursor.fetchall()
#     conn.close()

#     result = []

#     for claim in claims:
#         result.append({
#             "claim_id": claim[0],
#             "item_name": claim[1],
#             "claimant_name": claim[2],
#             "message": claim[3],
#             "status": claim[4],
#             "created_at": claim[5]
#         })

#     return jsonify(result)


# # Approve or Reject Claim
# @app.route('/api/claims/<int:claim_id>/status', methods=['PUT'])
# def update_claim_status(claim_id):

#     if 'user_id' not in session:
#         return jsonify({"message": "Please login first"}), 401

#     data = request.get_json(silent=True) or {}
#     new_status = data.get('status', '').lower()

#     if new_status not in ['approved', 'rejected']:
#         return jsonify({
#             "message": "Status must be approved or rejected"
#         }), 400

#     conn = get_connection()
#     cursor = conn.cursor()

#     try:
#         cursor.execute("""
#             SELECT claims.item_id, claims.status
#             FROM claims
#             JOIN items ON claims.item_id = items.id
#             WHERE claims.id = ? AND items.user_id = ?
#         """, (claim_id, session['user_id']))

#         claim = cursor.fetchone()

#         if not claim:
#             return jsonify({"message": "Claim not found"}), 404

#         if claim[1] != 'pending':
#             return jsonify({
#                 "message": "This claim has already been processed"
#             }), 400

#         if new_status == 'approved':
#             cursor.execute("""
#                 UPDATE claims
#                 SET status = 'rejected'
#                 WHERE item_id = ? AND status = 'pending'
#             """, (claim[0],))

#             cursor.execute("""
#                 UPDATE claims
#                 SET status = 'approved'
#                 WHERE id = ?
#             """, (claim_id,))

#             cursor.execute("""
#                 UPDATE items
#                 SET status = 'claimed'
#                 WHERE id = ?
#             """, (claim[0],))

#         else:
#             cursor.execute("""
#                 UPDATE claims
#                 SET status = 'rejected'
#                 WHERE id = ?
#             """, (claim_id,))

#         conn.commit()

#         return jsonify({
#             "message": "Claim " + new_status + " successfully!"
#         })

#     finally:
#         conn.close()

# if __name__ == '__main__':
#     app.run(debug=True)
from flask import Flask, request, jsonify, session
import os
import uuid
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

from database import create_tables, get_connection


app = Flask(__name__)

# Secret key for local development only.
# Replace with a secure environment variable before deployment.
app.secret_key = "campus_lost_found_dev_key"

# Create database tables
create_tables()


# --------------------------------------------------
# IMAGE UPLOAD CONFIGURATION
# --------------------------------------------------

UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_IMAGE_SIZE

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Return True when the filename has an allowed image extension."""
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------------------------
# HOME ROUTE
# --------------------------------------------------

@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to Campus Lost and Found Platform",
        "status": "Backend Running Successfully"
    })


# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or request.form

    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not full_name or not email or not password:
        return jsonify({"message": "All fields are required"}), 400

    if len(password) < 8:
        return jsonify({
            "message": "Password must be at least 8 characters"
        }), 400

    password_hash = generate_password_hash(password)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users (full_name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (full_name, email, password_hash)
        )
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


# --------------------------------------------------
# USER LOGIN
# --------------------------------------------------

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or request.form

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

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
        session["user_id"] = user[0]
        session["user_name"] = user[1]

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


# --------------------------------------------------
# USER DASHBOARD
# --------------------------------------------------

@app.route("/api/dashboard")
def dashboard():
    if "user_id" not in session:
        return jsonify({
            "message": "Please login first"
        }), 401

    return jsonify({
        "message": "Welcome to your Dashboard",
        "user": session["user_name"]
    })


# --------------------------------------------------
# USER LOGOUT
# --------------------------------------------------

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "message": "Logout successful!"
    })


# --------------------------------------------------
# ADD LOST OR FOUND ITEM (WITH OPTIONAL IMAGE)
# --------------------------------------------------

@app.route("/api/items", methods=["POST"])
def add_item():
    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    # Supports JSON requests without an image and form-data with an image.
    if request.is_json:
        data = request.get_json(silent=True) or {}
    else:
        data = request.form

    item_name = data.get("item_name", "").strip()
    description = data.get("description", "").strip()
    category = data.get("category", "").strip()
    location = data.get("location", "").strip()
    item_date = data.get("item_date", "")
    item_type = data.get("item_type", "").strip().lower()

    if not item_name or not item_type:
        return jsonify({
            "message": "Item name and type are required"
        }), 400

    if item_type not in ["lost", "found"]:
        return jsonify({
            "message": "Type must be lost or found"
        }), 400

    image_filename = None

    # Save an image only when one is provided.
    if "image" in request.files:
        image_file = request.files["image"]

        if image_file and image_file.filename:
            if not allowed_file(image_file.filename):
                return jsonify({
                    "message": "Only PNG, JPG, JPEG and GIF images are allowed"
                }), 400

            safe_original_name = secure_filename(image_file.filename)

            # Check again after securing the filename.
            if "." not in safe_original_name:
                return jsonify({
                    "message": "Invalid image filename"
                }), 400

            extension = safe_original_name.rsplit(".", 1)[1].lower()
            image_filename = f"{uuid.uuid4().hex}.{extension}"

            image_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                image_filename
            )
            image_file.save(image_path)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO items
            (
                user_id, item_name, description, category, location,
                item_date, item_type, image_filename
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                item_name,
                description,
                category,
                location,
                item_date,
                item_type,
                image_filename
            )
        )

        conn.commit()

        image_url = (
            f"/static/uploads/{image_filename}"
            if image_filename else None
        )

        return jsonify({
            "message": item_type.capitalize() + " item added successfully!",
            "image": image_filename,
            "image_url": image_url
        }), 201

    finally:
        conn.close()


# --------------------------------------------------
# GET ALL ACTIVE LOST AND FOUND ITEMS
# --------------------------------------------------

@app.route("/api/items", methods=["GET"])
def get_items():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id, item_name, description, category,
            location, item_date, item_type, image_filename
        FROM items
        WHERE status = 'active'
        ORDER BY id DESC
        """
    )

    items = cursor.fetchall()
    conn.close()

    item_list = []

    for item in items:
        image_url = (
            f"/static/uploads/{item[7]}"
            if item[7] else None
        )

        item_list.append({
            "id": item[0],
            "item_name": item[1],
            "description": item[2],
            "category": item[3],
            "location": item[4],
            "item_date": item[5],
            "item_type": item[6],
            "image": item[7],
            "image_url": image_url
        })

    return jsonify(item_list)


# --------------------------------------------------
# SEARCH LOST AND FOUND ITEMS
# --------------------------------------------------

@app.route("/api/items/search", methods=["GET"])
def search_items():
    keyword = request.args.get("q", "").strip()
    item_type = request.args.get("type", "").strip().lower()

    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT
            id, item_name, description, category,
            location, item_date, item_type, image_filename
        FROM items
        WHERE status = 'active'
    """

    params = []

    if keyword:
        query += """
            AND (
                item_name LIKE ?
                OR description LIKE ?
                OR category LIKE ?
                OR location LIKE ?
            )
        """
        search_keyword = f"%{keyword}%"
        params.extend([search_keyword] * 4)

    if item_type in ["lost", "found"]:
        query += " AND item_type = ?"
        params.append(item_type)

    query += " ORDER BY id DESC"

    cursor.execute(query, params)
    items = cursor.fetchall()
    conn.close()

    result = []

    for item in items:
        image_url = (
            f"/static/uploads/{item[7]}"
            if item[7] else None
        )

        result.append({
            "id": item[0],
            "item_name": item[1],
            "description": item[2],
            "category": item[3],
            "location": item[4],
            "item_date": item[5],
            "item_type": item[6],
            "image": item[7],
            "image_url": image_url
        })

    return jsonify(result)


# --------------------------------------------------
# SUBMIT CLAIM REQUEST
# --------------------------------------------------

@app.route("/api/items/<int:item_id>/claim", methods=["POST"])
def submit_claim(item_id):
    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT user_id, item_type, status
            FROM items
            WHERE id = ?
            """,
            (item_id,)
        )

        item = cursor.fetchone()

        if not item or item[2] != "active":
            return jsonify({"message": "Item not found"}), 404

        if item[1] != "found":
            return jsonify({
                "message": "Only found items can be claimed"
            }), 400

        if item[0] == session["user_id"]:
            return jsonify({
                "message": "You cannot claim your own item"
            }), 400

        cursor.execute(
            """
            INSERT INTO claims (item_id, claimant_id, message)
            VALUES (?, ?, ?)
            """,
            (item_id, session["user_id"], message)
        )

        conn.commit()

        return jsonify({
            "message": "Claim request submitted successfully!",
            "claim_id": cursor.lastrowid
        }), 201

    except Exception as e:
        if "UNIQUE constraint failed" in str(e):
            return jsonify({
                "message": "You have already claimed this item"
            }), 409

        return jsonify({
            "message": "Claim request failed"
        }), 500

    finally:
        conn.close()


# --------------------------------------------------
# VIEW CLAIM REQUESTS SUBMITTED BY LOGGED-IN USER
# --------------------------------------------------

@app.route("/api/my-claims", methods=["GET"])
def my_claims():
    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            claims.id, items.item_name, claims.message,
            claims.status, claims.created_at
        FROM claims
        JOIN items ON claims.item_id = items.id
        WHERE claims.claimant_id = ?
        ORDER BY claims.id DESC
        """,
        (session["user_id"],)
    )

    claims = cursor.fetchall()
    conn.close()

    result = []

    for claim in claims:
        result.append({
            "claim_id": claim[0],
            "item_name": claim[1],
            "message": claim[2],
            "status": claim[3],
            "created_at": claim[4]
        })

    return jsonify(result)


# --------------------------------------------------
# VIEW CLAIMS RECEIVED BY ITEM OWNER
# --------------------------------------------------

@app.route("/api/received-claims", methods=["GET"])
def received_claims():
    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            claims.id, items.item_name, users.full_name,
            claims.message, claims.status, claims.created_at
        FROM claims
        JOIN items ON claims.item_id = items.id
        JOIN users ON claims.claimant_id = users.id
        WHERE items.user_id = ?
        ORDER BY claims.id DESC
        """,
        (session["user_id"],)
    )

    claims = cursor.fetchall()
    conn.close()

    result = []

    for claim in claims:
        result.append({
            "claim_id": claim[0],
            "item_name": claim[1],
            "claimant_name": claim[2],
            "message": claim[3],
            "status": claim[4],
            "created_at": claim[5]
        })

    return jsonify(result)


# --------------------------------------------------
# APPROVE OR REJECT CLAIM
# --------------------------------------------------

@app.route("/api/claims/<int:claim_id>/status", methods=["PUT"])
def update_claim_status(claim_id):
    if "user_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    data = request.get_json(silent=True) or {}
    new_status = data.get("status", "").strip().lower()

    if new_status not in ["approved", "rejected"]:
        return jsonify({
            "message": "Status must be approved or rejected"
        }), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT claims.item_id, claims.status
            FROM claims
            JOIN items ON claims.item_id = items.id
            WHERE claims.id = ? AND items.user_id = ?
            """,
            (claim_id, session["user_id"])
        )

        claim = cursor.fetchone()

        if not claim:
            return jsonify({"message": "Claim not found"}), 404

        if claim[1] != "pending":
            return jsonify({
                "message": "This claim has already been processed"
            }), 400

        if new_status == "approved":
            # Reject other pending claims for the same item.
            cursor.execute(
                """
                UPDATE claims
                SET status = 'rejected'
                WHERE item_id = ? AND status = 'pending'
                """,
                (claim[0],)
            )

            # Approve the selected claim.
            cursor.execute(
                """
                UPDATE claims
                SET status = 'approved'
                WHERE id = ?
                """,
                (claim_id,)
            )

            # Mark the item as claimed.
            cursor.execute(
                """
                UPDATE items
                SET status = 'claimed'
                WHERE id = ?
                """,
                (claim[0],)
            )

        else:
            cursor.execute(
                """
                UPDATE claims
                SET status = 'rejected'
                WHERE id = ?
                """,
                (claim_id,)
            )

        conn.commit()

        return jsonify({
            "message": "Claim " + new_status + " successfully!"
        })

    finally:
        conn.close()


# --------------------------------------------------
# RUN FLASK APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
