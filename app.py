import os
import json
import hashlib
from flask import Flask, request, render_template_string

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
HASH_FILE = "hashes.json"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

if not os.path.exists(HASH_FILE):
    with open(HASH_FILE, "w") as f:
        json.dump({}, f)

def get_file_hash(file):
    sha256 = hashlib.sha256()
    file.seek(0)

    while chunk := file.read(4096):
        sha256.update(chunk)

    file.seek(0)
    return sha256.hexdigest()

@app.route("/", methods=["GET", "POST"])
def upload_file():
    message = ""

    if request.method == "POST":
        file = request.files["file"]

        if file:
            file_hash = get_file_hash(file)

            with open(HASH_FILE, "r") as f:
                hashes = json.load(f)

            if file_hash in hashes:
                message = "Duplicate File Detected! File already exists."
            else:
                filepath = os.path.join(UPLOAD_FOLDER, file.filename)
                file.save(filepath)

                hashes[file_hash] = file.filename

                with open(HASH_FILE, "w") as f:
                    json.dump(hashes, f, indent=4)

                message = "File uploaded successfully."

    return render_template_string("""
    <h2>Data Redundancy Removal System</h2>
    <form method="post" enctype="multipart/form-data">
        <input type="file" name="file">
        <input type="submit" value="Upload">
    </form>
    <p>{{message}}</p>
    """, message=message)

if __name__ == "__main__":
    app.run(debug=True)