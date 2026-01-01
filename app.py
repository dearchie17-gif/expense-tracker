from flask import Flask, render_template, request
import csv
import os

app = Flask(__name__)

CSV_FILE = "expenses.csv"
LIMIT = 300

def read_data():
    data = {}
    if not os.path.exists(CSV_FILE):
        return data

    with open(CSV_FILE, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            date = row["DATE"]
            data[date] = {
                "DATE": date,
                "FOOD": int(row["FOOD"]),
                "TRAVEL": int(row["TRAVEL"]),
                "HOBBIES": int(row["HOBBIES"]),
                "OTHERS": int(row["OTHERS"]),
                "TOTAL": int(row["TOTAL"])
            }
    return data


def write_data(data):
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        fieldnames = ["DATE", "FOOD", "TRAVEL", "HOBBIES", "OTHERS", "TOTAL"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in data.values():
            writer.writerow(row)


@app.route("/", methods=["GET", "POST"])
def index():
    data = read_data()
    alert = None
    warning = False

    if request.method == "POST":
        date = request.form.get("date")
        category = request.form.get("category").upper()
        amount = int(request.form.get("amount"))

        if date not in data:
            data[date] = {
                "DATE": date,
                "FOOD": 0,
                "TRAVEL": 0,
                "HOBBIES": 0,
                "OTHERS": 0,
                "TOTAL": 0
            }

        data[date][category] += amount
        data[date]["TOTAL"] = (
            data[date]["FOOD"]
            + data[date]["TRAVEL"]
            + data[date]["HOBBIES"]
            + data[date]["OTHERS"]
        )

        write_data(data)

        if data[date]["TOTAL"] > LIMIT:
            alert = "⚠️ Warning: You have spent more than ₹300 today!"
            warning = True
        else:
            alert = "Expense added successfully ✅"

    return render_template(
        "index.html",
        alert=alert,
        warning=warning,
        data=data
    )


if __name__ == "__main__":
    app.run(debug=True)
