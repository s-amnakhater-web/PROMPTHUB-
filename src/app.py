
import os
from flask import Flask, session, redirect, url_for

from controllers.auth import auth
from controllers.prompts import prompts
from models.database import init_db, close_db


app = Flask(__name__)

# Configuration
app.secret_key = os.environ.get(
    "SECRET_KEY", "local-development-key"
)

# Register controllers
app.register_blueprint(auth)
app.register_blueprint(prompts)

# Close database connection after each request
app.teardown_appcontext(close_db)

# Initialize database
with app.app_context():
    init_db()


# Home page
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("prompts.dashboard"))

    return redirect(url_for("prompts.library"))


# Run application
if __name__ == "__main__":
    app.run(debug=True)

