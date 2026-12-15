
import os

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_from_directory,
    session,
    redirect
)

from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

from db import get_db_connection


# --------------------------------
# FLASK CONFIGURATION
# --------------------------------

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "student-study-hub-development-key-change-before-deployment"
)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

ALLOWED_EXTENSIONS = {"pdf"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# --------------------------------
# DATABASE HELPER
# --------------------------------

def fetch_one_as_dict(cursor):
    row = cursor.fetchone()

    if row is None:
        return None

    columns = [column[0] for column in cursor.description]

    return dict(zip(columns, row))


def fetch_all_as_dict(cursor):
    rows = cursor.fetchall()

    columns = [column[0] for column in cursor.description]

    return [
        dict(zip(columns, row))
        for row in rows
    ]


# --------------------------------
# HOME PAGE
# --------------------------------

@app.route("/")
def home():

    if "user_id" not in session:
        return redirect("/login")

    return render_template("index.html")


# --------------------------------
# LOGIN
# --------------------------------

@app.route("/login", methods=["GET", "POST"])
@app.route("/login.html", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    role = data.get("role", "").strip().lower()

    if not email or not password or role not in ["student", "admin"]:
        return jsonify({
            "success": False,
            "message": "Please enter all login details."
        }), 400

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT user_id, name, email, password, role
            FROM app_users
            WHERE email = %s
            """,
            (email,)
        )

        user = fetch_one_as_dict(cursor)

        if (
            user
            and user["role"] == role
            and check_password_hash(user["password"], password)
        ):

            session.clear()

            session["user_id"] = user["user_id"]
            session["user_name"] = user["name"]
            session["user_role"] = user["role"]

            return jsonify({
                "success": True,
                "message": "Login successful!",
                "user": {
                    "user_id": user["user_id"],
                    "name": user["name"],
                    "email": user["email"],
                    "role": user["role"]
                }
            })

        return jsonify({
            "success": False,
            "message": "Invalid email or password."
        }), 401

    except Exception as error:

        print("Login Error:", error)

        return jsonify({
            "success": False,
            "message": "Login failed. Please try again."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# --------------------------------
# STUDENT REGISTRATION
# --------------------------------

@app.route("/register", methods=["GET", "POST"])
@app.route("/register.html", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    regno = data.get("regno", "").strip()
    email = data.get("email", "").strip().lower()
    year = data.get("year", "").strip()
    password = data.get("password", "")
    confirm_password = data.get("confirmPassword", "")

    if not all([name, regno, email, year, password, confirm_password]):
        return jsonify({
            "success": False,
            "message": "Please fill in all fields."
        }), 400

    if password != confirm_password:
        return jsonify({
            "success": False,
            "message": "Passwords do not match."
        }), 400

    if len(password) < 8:
        return jsonify({
            "success": False,
            "message": "Password must contain at least 8 characters."
        }), 400

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT user_id
            FROM app_users
            WHERE email = %s OR register_number = %s
            """,
            (email, regno)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({
                "success": False,
                "message": "Email or register number already exists."
            }), 409

        hashed_password = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO app_users
            (name, register_number, email, year_of_study, password, role)
            VALUES (%s, %s, %s, %s, %s, 'student')
            """,
            (
                name,
                regno,
                email,
                year,
                hashed_password
            )
        )

        connection.commit()

        print("STUDENT REGISTERED SUCCESSFULLY")

        return jsonify({
            "success": True,
            "message": "Registration successful! You can now log in."
        })

    except Exception as error:

        print("Registration Error:", error)

        if connection:
            connection.rollback()

        return jsonify({
            "success": False,
            "message": "Registration failed. Please try again."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# --------------------------------
# CHECK PDF FILE
# --------------------------------

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------
# UPLOAD STUDY MATERIALS
# --------------------------------

@app.route("/upload", methods=["POST"])
def upload_material():

    user_id = session.get("user_id")
    user_role = session.get("user_role")

    if not user_id or user_role not in ["student", "admin"]:
        return jsonify({
            "success": False,
            "message": "Please log in before uploading."
        }), 401

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    subject_name = request.form.get("subject", "").strip()
    material_type = request.form.get("material_type", "notes")

    file = request.files.get("file")

    if not title or not subject_name or not file or not file.filename:
        return jsonify({
            "success": False,
            "message": "Please fill all required fields."
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "message": "Only PDF files are allowed."
        }), 400

    if material_type not in ["notes", "question_paper", "other"]:
        return jsonify({
            "success": False,
            "message": "Invalid material type."
        }), 400

    filename = secure_filename(file.filename)

    if not filename:
        return jsonify({
            "success": False,
            "message": "Invalid file name."
        }), 400

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        # Find existing subject
        cursor.execute(
            """
            SELECT subject_id
            FROM subjects
            WHERE LOWER(subject_name) = LOWER(%s)
            ORDER BY subject_id
            LIMIT 1
            """,
            (subject_name,)
        )

        subject = cursor.fetchone()

        if subject:

            subject_id = subject[0]

        else:

            cursor.execute(
                """
                INSERT INTO subjects (subject_name)
                VALUES (%s)
                RETURNING subject_id
                """,
                (subject_name,)
            )

            subject_id = cursor.fetchone()[0]

        # Save PDF
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)

        # Insert material details
        cursor.execute(
            """
            INSERT INTO materials
            (title, description, material_type, file_name,
             subject_id, uploaded_by)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                title,
                description,
                material_type,
                filename,
                subject_id,
                user_id
            )
        )

        connection.commit()

        print("MATERIAL UPLOADED:", title)
        print("SUBJECT:", subject_name)

        return jsonify({
            "success": True,
            "message": "Material uploaded successfully!"
        })

    except Exception as error:

        print("Upload Error:", error)

        if connection:
            connection.rollback()

        return jsonify({
            "success": False,
            "message": "Upload failed. Please try again."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# --------------------------------
# LOGOUT
# --------------------------------

@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Logged out successfully."
    })


# --------------------------------
# GET ALL STUDY MATERIALS
# --------------------------------

@app.route("/get_materials", methods=["GET"])
def get_materials():

    if not session.get("user_id"):
        return jsonify({
            "success": False,
            "message": "Please log in to view study materials."
        }), 401

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                m.material_id,
                m.title,
                m.description,
                m.material_type,
                m.file_name,
                s.subject_name,
                u.name AS uploaded_by_name,
                TO_CHAR(m.uploaded_at, 'DD Mon YYYY') AS uploaded_at
            FROM materials m
            JOIN subjects s
                ON m.subject_id = s.subject_id
            JOIN app_users u
                ON m.uploaded_by = u.user_id
            ORDER BY m.uploaded_at DESC
            """
        )

        materials = fetch_all_as_dict(cursor)

        return jsonify({
            "success": True,
            "materials": materials
        })

    except Exception as error:

        print("Materials Error:", error)

        return jsonify({
            "success": False,
            "message": "Unable to load study materials."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# --------------------------------
# DASHBOARD STATISTICS
# --------------------------------

@app.route("/get_dashboard_stats", methods=["GET"])
def get_dashboard_stats():

    if not session.get("user_id"):
        return jsonify({
            "success": False,
            "message": "Please log in to access dashboard statistics."
        }), 401

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM materials")
        total_materials = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM subjects")
        total_subjects = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM app_users WHERE role = 'student'"
        )
        total_students = cursor.fetchone()[0]

        user_id = session.get("user_id")

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM materials
            WHERE uploaded_by = %s
            """,
            (user_id,)
        )

        upload_count = cursor.fetchone()[0]

        return jsonify({
            "success": True,
            "total_materials": total_materials,
            "total_subjects": total_subjects,
            "total_students": total_students,
            "upload_count": upload_count
        })

    except Exception as error:

        print("Dashboard Statistics Error:", error)

        return jsonify({
            "success": False,
            "message": "Unable to load dashboard statistics."
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# --------------------------------
# DOWNLOAD STUDY MATERIALS
# --------------------------------

@app.route("/download/<int:material_id>")
def download_material(material_id):

    if not session.get("user_id"):
        return redirect("/login")

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT file_name
            FROM materials
            WHERE material_id = %s
            """,
            (material_id,)
        )

        material = fetch_one_as_dict(cursor)

        if not material:
            return "Material not found.", 404

        return send_from_directory(
            app.config["UPLOAD_FOLDER"],
            material["file_name"],
            as_attachment=True
        )

    except Exception as error:

        print("Download Error:", error)

        return "Unable to download this material.", 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# --------------------------------
# RUN APPLICATION
# --------------------------------

if __name__ == "__main__":

    print("STUDENT STUDY HUB SERVER STARTED")

   app.run(host="0.0.0.0", port=5000, debug=True)
