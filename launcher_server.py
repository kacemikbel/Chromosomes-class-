from flask import Flask, jsonify
from flask_cors import CORS
import subprocess
import os
import sys
from pathlib import Path

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

@app.route('/launch-app', methods=['POST'])
def launch_app():
    try:
        # Get the directory of the current script
        current_dir = Path(__file__).parent.absolute()
        
        # Path to your Python application
        app_path = current_dir / "desktopappchro" / "login.py"
        
        # Launch the application
        if sys.platform == 'win32':
            # For Windows
            subprocess.Popen(['python', str(app_path)], 
                           creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            # For Unix-like systems
            subprocess.Popen(['python3', str(app_path)])
            
        return jsonify({"status": "success", "message": "Application launched successfully"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000) 