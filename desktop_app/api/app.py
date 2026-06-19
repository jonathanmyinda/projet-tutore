import sys
from pathlib import Path

from flask import Flask
from flask_cors import CORS

DESKTOP_DIR = Path(__file__).resolve().parents[1]
if str(DESKTOP_DIR) not in sys.path:
    sys.path.insert(0, str(DESKTOP_DIR))

from api.routes import api

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})
app.register_blueprint(api)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
