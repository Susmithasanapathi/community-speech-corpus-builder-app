from flask import Flask
import os
from backend.database import init_db
from backend.routes import register_routes

app = Flask(__name__)

UPLOAD_FOLDER = "recordings"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config['JSON_SORT_KEYS'] = False

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Initialize database
init_db()

# Register all routes
register_routes(app)

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)
