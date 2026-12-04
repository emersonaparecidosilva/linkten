import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "chave-secreta-padrao")

MONGO_URI = os.getenv("MONGO_URI")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "123456")

client = MongoClient(MONGO_URI)
db = client["linktree_clone"]
users_collection = db["users"]

@app.route("/", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        password = request.form.get("password")
        if password != ADMIN_PASSWORD:
            flash("Senha incorreta!", "error")
            return redirect(url_for("admin"))

        username = request.form.get("username", "").strip().lower()
        bio = request.form.get("bio", "").strip()
        avatar_url = request.form.get("avatar_url", "").strip()
        theme = request.form.get("theme", "dark").strip()
        
        types = request.form.getlist("type[]")
        titles = request.form.getlist("title[]")
        urls = request.form.getlist("url[]")
        contents = request.form.getlist("content[]")
        
        items = []
        for btn_type, t, u, c in zip(types, titles, urls, contents):
            t, u, c = t.strip(), u.strip(), c.strip()
            if not t:
                continue
            if btn_type == "link" and u:
                items.append({"type": "link", "title": t, "url": u, "content": ""})
            elif btn_type == "modal" and c:
                items.append({"type": "modal", "title": t, "url": u, "content": c})

        users_collection.update_one(
            {"username": username},
            {"$set": {
                "username": username,
                "bio": bio,
                "avatar_url": avatar_url,
                "theme": theme,
                "links": items
            }},
            upsert=True
        )
        return redirect(url_for("profile", username=username))

    edit_user = request.args.get("edit", "").strip().lower()
    user_data = users_collection.find_one({"username": edit_user}, {"_id": 0}) if edit_user else None
    return render_template("admin.html", user=user_data)

@app.route("/api/user/<username>")
def get_user_api(username):
    user_data = users_collection.find_one({"username": username.strip().lower()}, {"_id": 0})
    if not user_data:
        return jsonify({"error": "Usuário não encontrado"}), 404
    return jsonify(user_data)

@app.route("/<username>")
def profile(username):
    user_data = users_collection.find_one({"username": username.lower()})
    if not user_data:
        return "Perfil não encontrado.", 404
    return render_template("profile.html", user=user_data)

if __name__ == "__main__":
    app.run(debug=True)