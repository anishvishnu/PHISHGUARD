from flask import Flask, render_template, request, redirect, session, jsonify

app = Flask(__name__)
app.secret_key = "phishguard_secret"

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["username"] = request.form.get("username")
        return redirect("/dashboard")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect("/login")
    return render_template("dashboard.html", username=session["username"])

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/scan", methods=["POST"])
def scan():
    url = request.json.get("url", "").lower()
    score = 0
    reasons = []

    if not url.startswith("https"):
        score += 30
        reasons.append("No HTTPS detected")

    keywords = ["login", "verify", "bank", "secure", "account", "update"]
    if any(k in url for k in keywords):
        score += 30
        reasons.append("Suspicious keywords detected")

    if len(url) > 75:
        score += 20
        reasons.append("URL length is suspicious")

    if score >= 60:
        result = "PHISHING"
    elif score >= 30:
        result = "SUSPICIOUS"
    else:
        result = "SAFE"
        reasons.append("No suspicious indicators detected")

    return jsonify({
        "result": result,
        "score": score,
        "reasons": reasons
    })

if __name__ == "__main__":
    app.run(debug=True)
