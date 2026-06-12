from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

app = Flask(__name__)
app.secret_key = "powergymsecret"

# ---------------- MONGODB CONNECTION ----------------
try:
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)
    client.server_info()  # Check connection

    db = client["powergym_database"]
    users_collection = db["users"]
    contacts_collection = db["contacts"]

    print("✅ MongoDB Connected Successfully")

except ServerSelectionTimeoutError:
    print("❌ MongoDB Not Running. Please Start MongoDB Server.")
    users_collection = None
    contacts_collection = None


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------- ABOUT ----------------
@app.route("/about")
def about():
    return render_template("about.html")


# ---------------- SERVICES ----------------
@app.route("/services")
def services():
    return render_template("services.html")


# ---------------- MEMBERSHIP ----------------
@app.route("/membership")
def membership():
    return render_template("membership.html")

#----------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    selected_plan = request.args.get("plan")

    if request.method == "POST":
        print("FORM DATA:", request.form)   # 👈 ADD THIS LINE FOR DEBUG

        user_data = {
            "name": request.form.get("name"),
            "email": request.form.get("email"),
            "phone": request.form.get("phone"),
            "membership": request.form.get("plan")  # MUST BE 'plan'
        }

        if users_collection is not None:
            users_collection.insert_one(user_data)

        return redirect(url_for("home"))

    return render_template("register.html", plan=selected_plan)
# ---------------- CONTACT ----------------
@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        contact_data = {
            "name": request.form.get("name"),
            "email": request.form.get("email"),
            "message": request.form.get("message")
        }

        if contacts_collection is not None:
            contacts_collection.insert_one(contact_data)

        return redirect(url_for("home"))

    return render_template("contact.html")


# ---------------- ADMIN LOGIN ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "1234":

            if users_collection is not None:
                users = list(users_collection.find({}, {"_id": 0}))
            else:
                users = []

            if contacts_collection is not None:
                contacts = list(contacts_collection.find({}, {"_id": 0}))
            else:
                contacts = []

            return render_template("admin.html", users=users, contacts=contacts)

        else:
            return render_template("admin_login.html", error="Invalid Credentials")

    return render_template("admin_login.html")


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)