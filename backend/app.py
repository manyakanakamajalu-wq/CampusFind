from flask import Flask, jsonify, request, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask_cors import CORS
import mysql.connector
from dotenv import load_dotenv
import os
import uuid

load_dotenv()

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "uploads"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# SERVE UPLOADED ITEM IMAGES
@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename
    )


# DATABASE CONNECTION
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


# HOME
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to CampusFind Backend!"
    })


# DATABASE TEST
@app.route("/db-test")
def db_test():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT DATABASE()")
        database = cursor.fetchone()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "MySQL connected successfully!",
            "database": database[0]
        })

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# USER REGISTRATION
@app.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "message": "Invalid registration data"
            }), 400

        full_name = data.get("full_name")
        email = data.get("email")
        password = data.get("password")
        college_name = data.get("college_name")
        role = data.get("role")

        if not all([
            full_name, email, password,
            college_name, role
        ]):
            return jsonify({
                "message": "Please fill all fields"
            }), 400

        if str(role).lower() == "admin":
            return jsonify({
                "message": "Admin accounts must be created by an administrator"
            }), 403

        if len(password) < 6:
            return jsonify({
                "message": "Password must contain at least 6 characters"
            }), 400

        password_hash = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO users
            (full_name, email, password_hash, college_name, role)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                full_name,
                email,
                password_hash,
                college_name,
                role
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Registration successful!"
        }), 201

    except mysql.connector.IntegrityError:
        return jsonify({
            "message": "This email is already registered"
        }), 409

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# USER LOGIN
@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "message": "Invalid login data"
            }), 400

        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return jsonify({
                "message": "Please enter email and password"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user and check_password_hash(
            user["password_hash"], password
        ):
            return jsonify({
                "message": "Login successful!",
                "user": {
                    "user_id": user["user_id"],
                    "full_name": user["full_name"],
                    "email": user["email"],
                    "college_name": user["college_name"],
                    "role": user["role"]
                }
            }), 200

        return jsonify({
            "message": "Invalid email or password"
        }), 401

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# REPORT LOST ITEM
@app.route("/report-lost", methods=["POST"])
def report_lost():
    try:
        user_id = request.form.get("user_id")
        item_name = request.form.get("item_name")
        category = request.form.get("category")
        description = request.form.get("description")
        lost_date = request.form.get("lost_date")
        lost_location = request.form.get("lost_location")

        if not all([
            user_id, item_name, category,
            description, lost_date, lost_location
        ]):
            return jsonify({
                "message": "Please fill all required fields"
            }), 400

        # CHECK RECEIVED PHOTO
        print("FILES RECEIVED:", request.files.keys())

        image = request.files.get("item_photo")
        image_path = None

        if image and image.filename:
            print("PHOTO RECEIVED:", image.filename)

            filename = (
                str(uuid.uuid4()) + "_" +
                secure_filename(image.filename)
            )

            image.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

            image_path = filename

            print("PHOTO SAVED:", image_path)

        else:
            print("NO PHOTO RECEIVED")

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO lost_items
            (
                user_id, item_name, category, description,
                lost_date, lost_location, image_path
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                item_name,
                category,
                description,
                lost_date,
                lost_location,
                image_path
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Lost item reported successfully!"
        }), 201

    except Exception as error:
        print("REPORT LOST ERROR:", error)

        return jsonify({
            "message": str(error)
        }), 500


# REPORT FOUND ITEM
@app.route("/report-found", methods=["POST"])
def report_found():
    try:
        user_id = request.form.get("user_id")
        item_name = request.form.get("item_name")
        category = request.form.get("category")
        description = request.form.get("description")
        found_date = request.form.get("found_date")
        found_location = request.form.get("found_location")

        if not all([
            user_id, item_name, category,
            description, found_date, found_location
        ]):
            return jsonify({
                "message": "Please fill all required fields"
            }), 400

        image = request.files.get("item_photo")
        image_path = None

        if image and image.filename:
            filename = (
                str(uuid.uuid4()) + "_" +
                secure_filename(image.filename)
            )

            image.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

            image_path = filename

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO found_items
            (
                user_id, item_name, category, description,
                found_date, found_location, image_path
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                item_name,
                category,
                description,
                found_date,
                found_location,
                image_path
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Found item reported successfully!"
        }), 201

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# SEARCH ITEMS
@app.route("/search-items", methods=["GET"])
def search_items():
    try:
        name = request.args.get("name", "").strip()
        category = request.args.get("category", "").strip()
        item_type = request.args.get("type", "All").strip()

        if category.lower() in ["all", "all categories"]:
            category = ""

        if item_type.lower() in ["all", "all items", ""]:
            item_type = "All"

        elif item_type.lower() in ["lost", "lost items"]:
            item_type = "Lost"

        elif item_type.lower() in ["found", "found items"]:
            item_type = "Found"

        else:
            return jsonify({
                "message": "Invalid item type"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        results = []

        search_name = "%" + name + "%"
        search_category = "%" + category + "%"

        if item_type in ["All", "Lost"]:
            cursor.execute(
                """
                SELECT
                    item_id,
                    user_id,
                    item_name,
                    category,
                    description,
                    lost_date AS item_date,
                    lost_location AS item_location,
                    image_path,
                    'Lost' AS item_type
                FROM lost_items
                WHERE item_name LIKE %s
                AND category LIKE %s
                """,
                (search_name, search_category)
            )

            results.extend(cursor.fetchall())

        if item_type in ["All", "Found"]:
            cursor.execute(
                """
                SELECT
                    item_id,
                    user_id,
                    item_name,
                    category,
                    description,
                    found_date AS item_date,
                    found_location AS item_location,
                    image_path,
                    status,
                    'Found' AS item_type
                FROM found_items
                WHERE item_name LIKE %s
                AND category LIKE %s
                """,
                (search_name, search_category)
            )

            results.extend(cursor.fetchall())

        cursor.close()
        connection.close()

        return jsonify({
            "items": results
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# MY REPORTS
@app.route("/my-reports", methods=["GET"])
def my_reports():
    try:
        user_id = request.args.get("user_id")

        if not user_id:
            return jsonify({
                "message": "User ID is required"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT * FROM lost_items
            WHERE user_id = %s
            """,
            (user_id,)
        )

        lost_items = cursor.fetchall()

        cursor.execute(
            """
            SELECT * FROM found_items
            WHERE user_id = %s
            """,
            (user_id,)
        )

        found_items = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify({
            "lost_items": lost_items,
            "found_items": found_items,
            "total_lost": len(lost_items),
            "total_found": len(found_items),
            "total_reports": len(lost_items) + len(found_items)
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# SUBMIT CLAIM REQUEST
@app.route("/claim-item", methods=["POST"])
def claim_item():
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "message": "Please provide claim details"
            }), 400

        user_id = data.get("user_id")
        item_id = data.get("item_id")
        claim_description = data.get("claim_description")

        if not all([
            user_id, item_id, claim_description
        ]):
            return jsonify({
                "message": "Please provide all claim details"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT item_id, user_id, status
            FROM found_items
            WHERE item_id = %s
            """,
            (item_id,)
        )

        item = cursor.fetchone()

        if not item:
            cursor.close()
            connection.close()

            return jsonify({
                "message": "Item not found"
            }), 404

        if int(item["user_id"]) == int(user_id):
            cursor.close()
            connection.close()

            return jsonify({
                "message": "You cannot claim an item you reported"
            }), 403

        if item["status"] != "Found":
            cursor.close()
            connection.close()

            return jsonify({
                "message": "This item is not available for claiming"
            }), 400

        cursor.execute(
            """
            INSERT INTO claims
            (user_id, item_id, claim_description, claim_status)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, item_id, claim_description, "Pending")
        )

        cursor.execute(
            """
            INSERT INTO notifications (user_id, message)
            VALUES (%s, %s)
            """,
            (
                item["user_id"],
                "Someone has submitted a claim request for your found item."
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Claim request submitted successfully!",
            "claim_status": "Pending"
        }), 201

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# MY CLAIMS
@app.route("/my-claims", methods=["GET"])
def my_claims():
    try:
        user_id = request.args.get("user_id")

        if not user_id:
            return jsonify({
                "message": "User ID is required"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                c.claim_id,
                c.item_id,
                c.claim_description,
                c.claim_status,
                DATE_FORMAT(
                    c.created_at,
                    '%d-%m-%Y %h:%i %p'
                ) AS created_at,
                f.item_name
            FROM claims c
            JOIN found_items f
            ON c.item_id = f.item_id
            WHERE c.user_id = %s
            ORDER BY c.created_at DESC
            """,
            (user_id,)
        )

        claims = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify({
            "claims": claims
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# MANAGE CLAIMS
@app.route("/manage-claims", methods=["GET"])
def manage_claims():
    try:
        user_id = request.args.get("user_id")

        if not user_id:
            return jsonify({
                "message": "User ID is required"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                c.claim_id,
                c.item_id,
                c.claim_description,
                c.claim_status,
                c.created_at,
                f.item_name,
                u.full_name AS claimant_name,
                u.email AS claimant_email
            FROM claims c
            JOIN found_items f
            ON c.item_id = f.item_id
            JOIN users u
            ON c.user_id = u.user_id
            WHERE f.user_id = %s
            ORDER BY c.created_at DESC
            """,
            (user_id,)
        )

        claims = cursor.fetchall()

        for claim in claims:
            if claim["created_at"]:
                claim["created_at"] = claim["created_at"].strftime(
                    "%d-%m-%Y %I:%M %p"
                )

        cursor.close()
        connection.close()

        return jsonify({
            "claims": claims
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# APPROVE OR REJECT CLAIM
@app.route("/update-claim-status", methods=["POST"])
def update_claim_status():
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "message": "Please provide claim details"
            }), 400

        claim_id = data.get("claim_id")
        user_id = data.get("user_id")
        status = data.get("status")

        if not all([claim_id, user_id, status]):
            return jsonify({
                "message": "All fields are required"
            }), 400

        if status not in ["Approved", "Rejected"]:
            return jsonify({
                "message": "Invalid claim status"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                c.claim_id,
                c.claim_status,
                c.user_id AS claimant_id,
                f.item_id
            FROM claims c
            JOIN found_items f
            ON c.item_id = f.item_id
            WHERE c.claim_id = %s
            AND f.user_id = %s
            """,
            (claim_id, user_id)
        )

        claim = cursor.fetchone()

        if not claim:
            cursor.close()
            connection.close()

            return jsonify({
                "message": "Claim not found"
            }), 404

        if claim["claim_status"] != "Pending":
            cursor.close()
            connection.close()

            return jsonify({
                "message": "This claim has already been processed"
            }), 400

        cursor.execute(
            """
            UPDATE claims
            SET claim_status = %s
            WHERE claim_id = %s
            """,
            (status, claim_id)
        )

        if status == "Approved":
            cursor.execute(
                """
                UPDATE found_items
                SET status = 'Returned'
                WHERE item_id = %s
                """,
                (claim["item_id"],)
            )

        cursor.execute(
            """
            INSERT INTO notifications (user_id, message)
            VALUES (%s, %s)
            """,
            (
                claim["claimant_id"],
                "Your claim request has been " + status.lower() + "."
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Claim " + status.lower() + " successfully!"
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# ITEM STATUS MANAGEMENT
@app.route("/update-item-status", methods=["POST"])
def update_item_status():
    try:
        data = request.get_json() or {}

        item_id = data.get("item_id")
        user_id = data.get("user_id")
        status = data.get("status")

        if not all([item_id, user_id, status]):
            return jsonify({
                "message": "All fields are required"
            }), 400

        if status not in ["Found", "Returned"]:
            return jsonify({
                "message": "Invalid item status"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE found_items
            SET status = %s
            WHERE item_id = %s
            AND user_id = %s
            """,
            (status, item_id, user_id)
        )

        if cursor.rowcount == 0:
            connection.rollback()

            cursor.close()
            connection.close()

            return jsonify({
                "message": "Item not found or access denied"
            }), 404

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Item status updated successfully!",
            "status": status
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# ADMIN DASHBOARD
@app.route("/admin/dashboard", methods=["GET"])
def admin_dashboard():
    try:
        user_id = request.args.get("user_id")

        if not user_id:
            return jsonify({
                "message": "User ID is required"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT role FROM users
            WHERE user_id = %s
            """,
            (user_id,)
        )

        user = cursor.fetchone()

        if not user or str(user["role"]).lower() != "admin":
            cursor.close()
            connection.close()

            return jsonify({
                "message": "Admin access denied"
            }), 403

        cursor.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM users) AS total_users,
                (SELECT COUNT(*) FROM lost_items) AS total_lost_items,
                (SELECT COUNT(*) FROM found_items) AS total_found_items,
                (SELECT COUNT(*) FROM claims
                 WHERE claim_status = 'Pending') AS pending_claims,
                (SELECT COUNT(*) FROM claims
                 WHERE claim_status = 'Approved') AS approved_claims,
                (SELECT COUNT(*) FROM claims
                 WHERE claim_status = 'Rejected') AS rejected_claims
            """
        )

        stats = cursor.fetchone()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Admin dashboard loaded successfully",
            "statistics": stats
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# VIEW NOTIFICATIONS
@app.route("/notifications", methods=["GET"])
def get_notifications():
    try:
        user_id = request.args.get("user_id")

        if not user_id:
            return jsonify({
                "message": "User ID is required"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                notification_id,
                user_id,
                message,
                is_read,
                created_at
            FROM notifications
            WHERE user_id = %s
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        notifications = cursor.fetchall()

        for notification in notifications:
            if notification["created_at"]:
                notification["created_at"] = (
                    notification["created_at"].strftime(
                        "%d-%m-%Y %I:%M %p"
                    )
                )

        cursor.close()
        connection.close()

        return jsonify({
            "notifications": notifications
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# MARK NOTIFICATION AS READ
@app.route("/mark-notification-read", methods=["POST"])
def mark_notification_read():
    try:
        data = request.get_json() or {}

        notification_id = data.get("notification_id")
        user_id = data.get("user_id")

        if not notification_id or not user_id:
            return jsonify({
                "message": "Required fields are missing"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE notifications
            SET is_read = TRUE
            WHERE notification_id = %s
            AND user_id = %s
            """,
            (notification_id, user_id)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Notification marked as read"
        }), 200

    except Exception as error:
        return jsonify({"message": str(error)}), 500


# RUN SERVER
if __name__ == "__main__":
    app.run(debug=True)