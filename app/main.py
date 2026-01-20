from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from app.config import Config
from app.routes.devices import devices_bp
from app.routes.tests import tests_bp
import os

def create_app():
    app = Flask(__name__, static_folder="frontend", static_url_path="")

    CORS(app) # Enable CORS for all routes

    app.config.from_object(Config)

    # Register Blueprints
    app.register_blueprint(devices_bp, url_prefix="/api/devices")
    app.register_blueprint(tests_bp, url_prefix="/api/tests")

    @app.route("/")
    def serve_index():
        return send_from_directory(app.static_folder, "index.html")

    @app.route("/health")
    def health_check():
        return jsonify({"status": "healthy", "message": "Server is running"})

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
