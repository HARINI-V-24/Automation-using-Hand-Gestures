from flask import Flask, render_template
import subprocess
import sys
import os

app = Flask(__name__)

TASKS = {
    "presentation": "ppt",
    "youtube": "youtube_video",
    "game": "game",
    "coffee": "coffee_mania"
}

def run_script(folder_name):
    try:
        folder_path = os.path.abspath(folder_name)
        script_path = os.path.join(folder_path, "main.py")

        if not os.path.exists(script_path):
            print(f"❌ Script not found: {script_path}")
            return

        python_path = sys.executable

        # Proper quoting and set correct working directory
        cmd = f'start cmd /k "{python_path} main.py"'
        print(f"▶️ Running: {cmd} in {folder_path}")

        subprocess.Popen(cmd, cwd=folder_path, shell=True)

    except Exception as e:
        print(f"❌ Error running script: {e}")

@app.route("/")
def index():
    return render_template("template.html")

@app.route("/run/<task>")
def run_task(task):
    if task in TASKS:
        run_script(TASKS[task])
    return ""

if __name__ == "__main__":
    app.run(debug=True)
