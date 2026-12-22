from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required

app = Flask(__name__)

# Store sessions on the server's filesystem instead of in cookies
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///fitness.db")

@app.after_request
def after_request(response):
    """Stop browsers caching responses, so you always see your latest changes."""
    response.headers["Cache-Control"] = "no-cache, no store, must-revalidate"
    return response


@app.route("/register", methods=["GET", "POST"])
def register():
    # User reached via POST (as by submitting a form via POST)
    if request.method == "POST":
        #Ensure username was submitted
        username = request.form.get("username")
        if not username:
            return apology("Must provide username", 400)

        #Ensure password was submitted
        password = request.form.get("password")
        if not password:
            return apology("Must provide password", 400)

        #Ensure confirmation was submitted
        confirmation = request.form.get("confirmation")
        if not confirmation:
            return apology("Must provide confirmation", 400)

        # If passwords don't match
        if password != confirmation:
            return apology("Passwords do not match", 400)

        # Generate password hash
        hash_password = generate_password_hash(password)

        # Query the user into users
        try:
            db.execute("INSERT INTO users(username, hash) VALUES(?, ?)", username, hash_password)
        except ValueError:
            return apology("Username already taken", 400)

        # Redirect the user to the home page
        return redirect("/")

    # User reached via GET (as by clicking or via redirect)
    else:
        return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("Must provide username", 403)

        # Ensure password was submitted
        if not request.form.get("password"):
            return apology("Must provide password", 403)

        # Query the database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
            )


        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to the home page
        return redirect("/")
    
    # User reached route via GET (as by clicking or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect the user to the home page
    return redirect("/")


@app.route("/")
@login_required
def index():
    """Show recent workouts"""
    rows = db.execute(
        """
        SELECT sets.date, exercises.name, exercises.muscle_group, 
                sets.sets_number, sets.reps, sets.weight
        FROM sets
        JOIN exercises ON sets.exercise_id = exercises.id
        WHERE sets.user_id = ?
            AND sets.date IN (
                SELECT DISTINCT date FROM sets
                WHERE user_id = ?
                ORDER BY date DESC
                LIMIT 5
            )
        ORDER BY sets.date DESC, exercises.muscle_group, exercises.name, sets.sets_number
        """, 
        session["user_id"], session["user_id"]
    )
    return render_template("index.html", rows=rows)

MUSCLE_GROUPS = ["Chest", "Shoulders", "Back", "Legs", "Biceps", "Triceps", "Core"]

@app.route("/exercises", methods=["GET", "POST"])
@login_required
def exercises():
    """Add an exercise (POST) and list your exercises (GET)"""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        muscle_group = request.form.get("muscle_group")

        # If name is empty
        if not name:
            return apology("Must provide name", 400)

        # If muscle_group is empty
        if not muscle_group:
            return apology("Must provide muscle group", 400)
        
        if muscle_group not in MUSCLE_GROUPS:
            return apology("Invalid muscle group", 400)

        # Reject duplicates for this user
        existing = db.execute(
            "SELECT id FROM exercises WHERE user_id = ? AND LOWER(name) = LOWER(?)", 
            session["user_id"], name
        )

        # if existing has any rows -> apology("Exercise already exists", 400)
        if len(existing) > 0:
            return apology("Exercise already exists", 400)
        
        db.execute(
            "INSERT INTO exercises(user_id, name, muscle_group) VALUES(?, ?, ?)"
            , session["user_id"], name, muscle_group
        )
        return redirect("/exercises")

    # GET: Load this user's exercises
    rows = db.execute(
        "SELECT name, muscle_group FROM exercises WHERE user_id = ? ORDER BY muscle_group, name",
        session["user_id"]
    )
    return render_template("exercises.html", exercises=rows, muscle_groups=MUSCLE_GROUPS)


@app.route("/log", methods=["GET", "POST"])
@login_required
def log():
    """Show log sets for an exercise"""
    return ("TODO")


@app.route("/history")
@login_required
def history():
    """Show past sets, newest first"""
    return ("TODO")