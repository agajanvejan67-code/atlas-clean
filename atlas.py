import datetime
import datetime

today = datetime.date.today()
print("ATLAS AI Performance System v0.4")

current_time = datetime.datetime.now()
hour = current_time.hour

def morning_protocol(avg_score, weight):

    print("\n🌅 ATLAS SABAH PROTOKOLÜ\n")

    protein_target = weight * 2

    if avg_score < 50:
        print("Bugün disiplin günü.")
        print(f"Günlük protein hedefin: {protein_target}g")
        print("Tüm hedefler eksiksiz yapılacak.")
        print("Bahane yok.")
    elif avg_score < 75:
        print("Dengeli bir gün.")
        print(f"Protein hedefin: {protein_target}g")
        print("İvme kazan.")
    else:
        print("Yüksek performans modundasın.")
        print("Bugün sınırlarını zorla.")

weight = float(input("Kilon (kg): "))
sleep = float(input("Uyku (saat): "))
calories = int(input("Bugün aldığın kalori: "))
protein = int(input("Bugün aldığın protein (g): "))
workout = input("Antrenman yaptın mı? (evet/hayır): ")

protein_target = weight * 2
calorie_target = weight * 35

discipline_score = 0

protein_diff = protein_target - protein
calorie_diff = calorie_target - calories

# Skor Hesaplama
if protein >= protein_target:
    discipline_score += 25

if sleep >= 7:
    discipline_score += 25

if workout.lower() == "evet":
    discipline_score += 25

if calories >= calorie_target:
    discipline_score += 25

# Karakter Belirleme
if discipline_score < 40:
    user_type = "Kaytaran"
elif discipline_score < 70:
    user_type = "Dengeli"
elif discipline_score < 90:
    user_type = "Disiplinli"
else:
    user_type = "Elite"

print("\nDisiplin Skorun:", discipline_score, "/100")
print("Kullanıcı Tipi:", user_type)

# DOSYAYA KAYDETME
with open("atlas_log.txt", "a", encoding="utf-8") as file:
    file.write(f"{today} | Kilo:{weight} | Uyku:{sleep} | Kalori:{calories} | Protein:{protein} | Skor:{discipline_score} | Tip:{user_type}\n")

print("\nVeriler kaydedildi ✅")

import os
print("Dosya yolu:", os.getcwd())

# GEÇMİŞ VERİYİ OKUMA

scores = []

with open("atlas_log.txt", "r", encoding="utf-8") as file:
    lines = file.readlines()
    for line in lines:
        parts = line.split("|")
        for part in parts:
            if "Skor:" in part:
                score_value = int(part.strip().replace("Skor:", ""))
                scores.append(score_value)

# Son 3 gün ortalaması
if len(scores) >= 3:
    last_3 = scores[-3:]
    avg_last_3 = sum(last_3) / 3
    print(f"\nSon 3 Gün Ortalama Disiplin Skoru: {round(avg_last_3,1)}")

    if avg_last_3 < 50:
        print("Son 3 gündür düşüş var. Sert mod aktif.")
    elif avg_last_3 < 75:
        print("Performans stabil ama gelişebilir.")
    else:
        print("Yüksek performans trendi.")
else:
    print("\nTrend analizi için en az 3 gün veri gerekli.")

# SABAH MESAJI (05:00 - 12:00 arası)

if 5 <= hour < 12:
    morning_protocol(avg_last_3, weight)

def atlas_ai(weight, sleep, calories, protein, discipline_score, user_type, avg_score):

    print("\n--- ATLAS ANALİZ ---\n")

    if user_type == "Kaytaran":
        print("Son günlerde standartlarının altındasın.")
        if sleep < 6:
            print("Uyku performansı sabote ediyor.")
        if protein < weight * 2:
            print("Protein yetersiz.")

    elif user_type == "Dengeli":
        print("Potansiyelin var ama zorlamıyorsun.")
        if avg_score < 60:
            print("Trend düşüşte. İvme kazanmalısın.")

    elif user_type == "Disiplinli":
        print("Performans iyi. İnce ayar zamanı.")

    else:
        print("Elite seviye. Standardı koru.")


    if avg_score < 30:
        print("🔴 AŞIRI SERT MOD AKTİF")
        print("- Yarın tüm hedefler eksiksiz yapılacak.")
        print("- 8 saat uyku zorunlu.")
        print("- Antrenman iptal yok.")
        print("- Şeker ve boş kalori yasak.")

    elif avg_score < 50:
        print("🟠 SERT MOD")
        print("- %100 hedef tuttur.")
        print("- Minimum 7 saat uyku.")
        print("- Antrenmanı aksatma.")

    elif avg_score < 75:
        print("🟡 NORMAL MOD")
        print("- 7+ saat uyku")
        print("- Protein hedefini tuttur")
        print("- Planlanan antrenmanı yap")

    else:
        print("🟢 ELITE MOD")
        print("- İnce optimizasyon yap.")
        print("- Performans artışı hedefle.")
        print("- Disiplini düşürme.")


if len(scores) >= 3:
    avg_last_3 = sum(scores[-3:]) / 3
else:
    avg_last_3 = discipline_score

atlas_ai(weight, sleep, calories, protein, discipline_score, user_type, avg_last_3)

if True:
    morning_protocol(avg_last_3, weight)