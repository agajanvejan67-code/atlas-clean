from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import date, timedelta

app = Flask(__name__)
app.secret_key = "supersecretkey"


# --------------------------
# DATABASE INIT
# --------------------------

def init_db():
    conn = sqlite3.connect("atlas.db")
    cursor = conn.cursor()

    # USERS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            target INTEGER DEFAULT 70,
            current_streak INTEGER DEFAULT 0,
            last_entry_date TEXT,
            weight REAL,
            height REAL,
            age INTEGER,
            gender TEXT,
            activity_level REAL,
            goal TEXT DEFAULT 'maintain'
        )
    """)

    # SCORES TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            score INTEGER,
            user_type TEXT,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # CALORIES TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            calories_taken INTEGER,
            protein INTEGER,
            carbs INTEGER,
            fat INTEGER,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # CHECKINS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            sleep REAL,
            energy INTEGER,
            stress INTEGER,
            mood TEXT,
            notes TEXT,
            coach_message TEXT,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

init_db()

def calculate_tdee(weight, height, age, gender, activity):
    if gender == "male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    return int(bmr * activity)


# --------------------------
# HOME (Dashboard)
# --------------------------

@app.route("/", methods=["GET"])
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("atlas.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT score FROM scores WHERE user_id=? ORDER BY date ASC",
        (session["user_id"],)
    )
    data = cursor.fetchall()

    cursor.execute(
        "SELECT current_streak FROM users WHERE id=?",
        (session["user_id"],)
    )
    streak_result = cursor.fetchone()
    current_streak = streak_result[0] if streak_result else 0

    conn.close()

    scores = [row[0] for row in data]

    average = round(sum(scores) / len(scores), 2) if scores else 0
    last7_scores = scores[-7:] if len(scores) >= 7 else scores
    last7_average = round(sum(last7_scores) / len(last7_scores), 2) if last7_scores else 0

    return render_template(
        "index.html",
        average=average,
        last7_average=last7_average,
        current_streak=current_streak
    )


# --------------------------
# CALCULATE
# --------------------------

@app.route("/calculate", methods=["GET", "POST"])
def calculate():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        weight = float(request.form["weight"])
        sleep = float(request.form["sleep"])
        calories = int(request.form["calories"])
        protein = int(request.form["protein"])
        workout = request.form["workout"]

        protein_target = weight * 2
        calorie_target = weight * 35

        discipline_score = 0

        if protein >= protein_target:
            discipline_score += 25
        if sleep >= 7:
            discipline_score += 25
        if workout == "evet":
            discipline_score += 25
        if calories >= calorie_target:
            discipline_score += 25

        if discipline_score < 40:
            user_type = "Kaytaran"
        elif discipline_score < 70:
            user_type = "Dengeli"
        elif discipline_score < 90:
            user_type = "Disiplinli"
        else:
            user_type = "Elite"

        conn = sqlite3.connect("atlas.db")
        cursor = conn.cursor()

        # Skor kaydet
        cursor.execute(
            "INSERT INTO scores (user_id, score, user_type) VALUES (?, ?, ?)",
            (session["user_id"], discipline_score, user_type)
        )

        # STREAK GÜNCELLE
        today = str(date.today())

        cursor.execute(
            "SELECT current_streak, last_entry_date FROM users WHERE id=?",
            (session["user_id"],)
        )
        result = cursor.fetchone()

        if result:
            current_streak, last_entry = result
        else:
            current_streak = 0
            last_entry = None

        if last_entry == today:
            pass
        elif last_entry == str(date.today() - timedelta(days=1)):
            current_streak += 1
        else:
            current_streak = 1

        cursor.execute(
            "UPDATE users SET current_streak=?, last_entry_date=? WHERE id=?",
            (current_streak, today, session["user_id"])
        )

        conn.commit()
        conn.close()

        return redirect(url_for("history"))

    return render_template("calculate.html")


# --------------------------
# HISTORY
# --------------------------

@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("atlas.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT score, date FROM scores WHERE user_id=? ORDER BY date ASC",
        (session["user_id"],)
    )
    data = cursor.fetchall()

    cursor.execute(
        "SELECT target, current_streak FROM users WHERE id=?",
        (session["user_id"],)
    )
    result = cursor.fetchone()

    if result:
        user_target, current_streak = result
    else:
        user_target = 70
        current_streak = 0

    conn.close()

    scores = [row[0] for row in data]
    dates = [row[1] for row in data]

    average = round(sum(scores) / len(scores), 2) if scores else 0
    last7_scores = scores[-7:] if len(scores) >= 7 else scores
    last7_average = round(sum(last7_scores) / len(last7_scores), 2) if last7_scores else 0

    trend = "Yeterli veri yok"
    if len(scores) >= 2:
        if scores[-1] > scores[-2]:
            trend = "📈 Performans yükseliyor"
        elif scores[-1] < scores[-2]:
            trend = "📉 Performans düşüyor"
        else:
            trend = "➖ Performans stabil"

    if last7_average >= user_target:
        performance_comment = "🔥 Hedefinin üstündesin!"
    else:
        performance_comment = "⚠️ Hedefinin altındasın."

    coach_message = ""

    if scores:
        latest_score = scores[-1]
        difference = latest_score - user_target

        if current_streak >= 30:
            coach_message = f"{current_streak} günlük disiplin çok güçlü. Artık seviyeni zorlayabilirsin."

        elif difference >= 10:
            coach_message = "Hedefinin çok üstündesin. Performans zirveye gidiyor."

        elif difference >= 0:
            coach_message = "Hedefinin üstündesin. İstikrarı koru."

        elif difference > -10:
            coach_message = "Hedefe yakınsın. Ufak optimizasyon yap."

        else:
            coach_message = "Performans düşüşte. Uyku ve protein kontrolü yap."

    else:
        coach_message = "İlk performansını girerek başla."

    current_streak = 10

    if current_streak >= 180:
        badge = "👑 Elite"
    elif current_streak >= 90:
        badge = "🥇 Gold"
    elif current_streak >= 30:
        badge = "🥈 Silver"
    elif current_streak >= 7:
        badge = "🥉 Bronze"
    else:
        badge = "—"

    return render_template(
        "history.html",
        scores=scores,
        dates=dates,
        average=average,
        last7_average=last7_average,
        trend=trend,
        performance_comment=performance_comment,
        user_target=user_target,
        current_streak=current_streak,
        badge=badge,
        coach_message=coach_message
    )


# --------------------------
# SET TARGET
# --------------------------

@app.route("/set_target", methods=["POST"])
def set_target():
    if "user_id" not in session:
        return redirect(url_for("login"))

    target = int(request.form["target"])

    conn = sqlite3.connect("atlas.db")
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET target=? WHERE id=?",
        (target, session["user_id"])
    )
    conn.commit()
    conn.close()

    return redirect(url_for("history"))


# --------------------------
# AUTH
# --------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        conn = sqlite3.connect("atlas.db")
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "Bu kullanıcı adı zaten alınmış."

        conn.close()
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("atlas.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, password FROM users WHERE username=?",
            (username,)
        )
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect(url_for("home"))
        else:
            return "Kullanıcı adı veya şifre yanlış."

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# --------------------------

@app.route("/checkin", methods=["GET", "POST"])
def checkin():
    if "user_id" not in session:
        return redirect(url_for("login"))

    coach_message = None

    conn = sqlite3.connect("atlas.db")
    cursor = conn.cursor()

    if request.method == "POST":
        user_text = request.form["message"].lower()

        # Varsayılan değerler
        sleep = 7
        energy = 5
        stress = 5

        # Basit kelime analizi
        if "uyku" in user_text or "saat" in user_text:
            import re
            numbers = re.findall(r'\d+', user_text)
            if numbers:
                sleep = float(numbers[0])

        if "yorgun" in user_text:
            energy = 3
        if "enerji" in user_text and "düşük" in user_text:
            energy = 3
        if "stres" in user_text:
            stress = 8

        # Mesaj Havuzu
        import random
        low_sleep_messages = [
            "Uyku süren düşük. Vücudun toparlanmak istiyor.",
            "Az uyku uzun vadede performansı düşürür.",
            "Bugün kendini zorlamadan ilerlemen daha mantıklı."
        ]
        high_stress_messages = [
            "Stres seviyen yüksek görünüyor. Tempoyu biraz düşür.",
            "Zihinsel yük fazlaysa fiziksel yükü azalt.",
            "Bugün sakin kalmak stratejik bir hamle olabilir."
        ]
        low_energy_messages = [
            "Enerjin düşük. Hafif bir gün planla.",
            "Vücudun dinlenme sinyali veriyor.",
            "Bugün recovery günü olabilir."
        ]
        good_day_messages = [
            "Bugün potansiyelin yüksek görünüyor.",
            "Disiplinin oturuyor. Standardını artır.",
            "Bugün seviyeni zorlayabilirsin."
        ]

        if sleep < 6:
            coach_message = random.choice(low_sleep_messages)
        elif stress > 7:
            coach_message = random.choice(high_stress_messages)
        elif energy < 4:
            coach_message = random.choice(low_energy_messages)
        else:
            coach_message = random.choice(good_day_messages)

        # 🧠 DÜNKÜ UYKUYLA KIYASLAMA (Sadece POST içindeyken çalışır)
        cursor.execute("""
            SELECT sleep FROM checkins
            WHERE user_id=?
            ORDER BY date DESC
            LIMIT 1
        """, (session["user_id"],))
        previous = cursor.fetchone()

        # Eğer geçmişte en az 1 check-in varsa kıyasla
        if previous is not None:
            yesterday_sleep = previous[0]
            if sleep > yesterday_sleep:
                coach_message += " Dün daha az uyumuştun, bu iyi bir gelişme."
            elif sleep < yesterday_sleep:
                coach_message += " Dün daha fazla uyumuştun, buna dikkat et."

        # Veritabanına kaydet
        cursor.execute("""
            INSERT INTO checkins (user_id, sleep, energy, stress, mood, notes, coach_message)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (session["user_id"], sleep, energy, stress, "text", user_text, coach_message))

        conn.commit()

    # Geçmiş mesajları yükle
    cursor.execute("""
        SELECT notes, coach_message, date
        FROM checkins
        WHERE user_id=?
        ORDER BY date DESC
        LIMIT 10
    """, (session["user_id"],))

    rows = cursor.fetchall()
    conn.close()

    return render_template(
        "checkin.html",
        rows=rows,
        coach_message=coach_message
    )

def calculate_macros(weight, height, age, gender, activity, goal):
    if gender == "male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    tdee = bmr * activity

    # hedefe göre kalori ayarı
    if goal == "cut":
        tdee -= 300
    elif goal == "bulk":
        tdee += 300

    protein = weight * 2
    fat = weight * 0.8

    protein_cal = protein * 4
    fat_cal = fat * 9

    remaining_cal = tdee - (protein_cal + fat_cal)
    carbs = remaining_cal / 4

    return int(tdee), int(protein), int(carbs), int(fat)

@app.route("/calories", methods=["GET", "POST"])
def calories():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("atlas.db")
    cursor = conn.cursor()

    if request.method == "POST":
        calories_taken = int(request.form["calories"])
        protein = int(request.form["protein"])
        carbs = int(request.form["carbs"])
        fat = int(request.form["fat"])

        cursor.execute("""
            INSERT INTO calories (user_id, calories_taken, protein, carbs, fat)
            VALUES (?, ?, ?, ?, ?)
        """, (session["user_id"], calories_taken, protein, carbs, fat))

        conn.commit()

    # Profil bilgisi al
    cursor.execute("""
        SELECT weight, height, age, gender, activity_level, goal
        FROM users WHERE id=?
    """, (session["user_id"],))

    profile = cursor.fetchone()

    if profile and all(profile):
        weight, height, age, gender, activity, goal = profile

        tdee, protein_target, carbs_target, fat_target = calculate_macros(
            weight, height, age, gender, activity, goal
        )
    else:
        tdee = None
        protein_target = None
        carbs_target = None
        fat_target = None

    cursor.execute("""
        SELECT calories_taken, protein, carbs, fat, date
        FROM calories
        WHERE user_id=?
        ORDER BY date DESC
        LIMIT 7
    """, (session["user_id"],))

    rows = cursor.fetchall()
    conn.close()

    return render_template(
        "calories.html",
        rows=rows,
        tdee=tdee,
        protein_target=protein_target,
        carbs_target=carbs_target,
        fat_target=fat_target
    )

@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("atlas.db")
    cursor = conn.cursor()

    if request.method == "POST":
        weight = float(request.form["weight"])
        height = float(request.form["height"])
        age = int(request.form["age"])
        gender = request.form["gender"]
        activity = float(request.form["activity"])
        goal = request.form["goal"]

        cursor.execute("""
            UPDATE users
            SET weight=?, height=?, age=?, gender=?, activity_level=?, goal=?
            WHERE id=?
        """, (weight, height, age, gender, activity, goal, session["user_id"]))

        conn.commit()

    cursor.execute("""
        SELECT weight, height, age, gender, activity_level, goal
        FROM users WHERE id=?
    """, (session["user_id"],))

    data = cursor.fetchone()
    conn.close()

    return render_template("profile.html", data=data)

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)