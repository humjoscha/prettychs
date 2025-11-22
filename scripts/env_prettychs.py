from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash
import mysql.connector
import os
from dotenv import load_dotenv

# 🔐 Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    full_name = data.get('full_name')
    email = data.get('email')
    password = data.get('password')

    # 🚨 Validate required fields
    if not full_name or not email or not password:
        return jsonify({"error": "Missing required fields"}), 400

    # 🔒 Hash the password securely
    password_hash = generate_password_hash(password)

    try:
        # 🛠️ Connect to MySQL using .env credentials
        db = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "S1mpL3@gooD"),
            database=os.getenv("DB_NAME", "prettychs")
        )
        cursor = db.cursor()

        # 🧾 Debug log
        print(f"Registering user: {full_name} ({email})")

        # 📥 Insert user into database
        cursor.execute("""
            INSERT INTO users (
                full_name, email, password_hash, created_at, phone, token, is_verified
            ) VALUES (%s, %s, %s, NOW(), %s, %s, %s)
        """, (full_name, email, password_hash, "", "", 0))

        db.commit()

        return jsonify({"message": "User registered successfully"}), 201

    except mysql.connector.IntegrityError as err:
        if "Duplicate entry" in str(err):
            return jsonify({"error": "Email already registered"}), 409
        print("Integrity error:", err)
        return jsonify({"error": str(err)}), 500

    except Exception as err:
        print("Unexpected error:", err)
        return jsonify({"error": str(err)}), 500

    finally:
        # 🧹 Clean up
        if 'cursor' in locals(): cursor.close()
        if 'db' in locals(): db.close()

# End of /register route

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    # 🚨 Validate input
    if not email or not password:
        return jsonify({"error": "Missing email or password"}), 400

    try:
        # 🛠️ Connect to MySQL
        db = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "S1mpL3@gooD"),
            database=os.getenv("DB_NAME", "prettychs")
        )
        cursor = db.cursor(dictionary=True)

        # 🔍 Look up user by email
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user:
            return jsonify({"error": "User not found"}), 404

        # 🔒 Check password
        if not check_password_hash(user['password_hash'], password):
            return jsonify({"error": "Invalid password"}), 401

        # ✅ Success
        return jsonify({
            "message": "Login successful",
            "user": {
                "id": user['id'],
                "full_name": user['full_name'],
                "email": user['email'],
                "is_verified": user['is_verified']
            }
        }), 200

    except Exception as err:
        print("Login error:", err)
        return jsonify({"error": str(err)}), 500

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'db' in locals(): db.close()

# ✅ Run the app
if __name__ == '__main__':
    app.run(debug=True)