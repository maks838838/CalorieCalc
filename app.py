import json
import csv
import argparse
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
app = Flask(__name__)
def load_limit_calories():
    try:
        with open("limit_calories.json", "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return None
def save_limit_calories(limit_calories):
    with open("limit_calories.json", "w") as file:
        json.dump(limit_calories, file, indent=4)
def load_food_list():
    try:
        with open("food_list.json", "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
def save_food_list(food_list):
    with open("food_list.json", "w") as file:
        json.dump(food_list, file, indent=4)
def delete_day(food_list, time):
    new_food_list = []

    for food in food_list:
        if food["date"] != time:
            new_food_list.append(food)

    save_food_list(new_food_list)
def delete_id(food_list, food_id):
    new_food_list = []

    for food in food_list:
        if food["id"] != food_id:
            new_food_list.append(food)

    save_food_list(new_food_list)
def food_week(food_list, week):
    if not week:
        year, week_number, _  = datetime.now().isocalendar()
        week = f"{year}-W{week_number:02d}"
    summ1 = 0 
    filtered_food = []
    for food in food_list:
        food_date = datetime.strptime(food["date"], "%Y-%m-%d")
        year, week_number, _ = food_date.isocalendar()
        if f"{year}-W{week_number:02d}" == week:
            filtered_food.append(food)
    for food in filtered_food:
        summ1 += int(food["calories"])
    return filtered_food, summ1
@app.route("/", methods=["GET", "POST"])
def main():
    
    today = datetime.now().strftime("%Y-%m-%d")
    year, week_number, _ = datetime.now().isocalendar()
    current_week = f"{year}-W{week_number:02d}"
    limit_calories = load_limit_calories()
    food_list = load_food_list()
    summ = 0 
    food_names = sorted(set(food["description"] for food in food_list))
    food_stats = {}
    for food in food_list:
        name = food["description"]
        if name not in food_stats:
            food_stats[name] = {
            "count": 0,
            "calories": 0}
        food_stats[name]["count"] += 1
        food_stats[name]["calories"] += int(food["calories"])
    for food in food_list:
        summ += int(food["calories"])
    if request.method == "POST":
        action = request.form.get("action")
        if action == "delete_all":
            try:
                time = request.form["time"]
            except ValueError:
                return redirect(url_for("main"))
            delete_day(food_list, time)
            return redirect(url_for("main"))
        elif action =="delete_id":
            try:
                id = int(request.form["id"])
            except ValueError:
                return redirect(url_for("main"))
            delete_id(food_list, food_id)
            return redirect(url_for("main"))
        elif action =="add":
            food = request.form.get("food")
            calories = request.form.get("calories")
            time = request.form["time"]
            if not food or not calories:
                return redirect(url_for("main"))
            if not time:
                time = datetime.now().strftime("%Y-%m-%d")
            if len(food_list) == 0:
                    food_id = 1
            else:
                food_id = food_list[-1]["id"]+1
            new_food = {"id": food_id, "calories": calories, "description": food, "date": time}
            food_list.append(new_food)
            save_food_list(food_list)
            save_limit_calories(limit_calories)
            return redirect(url_for("main"))
        elif action =="add limit":
            try:
                limit_calories = request.form.get("limit_calories")
            except ValueError:
                return redirect(url_for("main"))
            if limit_calories:
                save_limit_calories(limit_calories)
            return redirect(url_for("main"))
        week = request.form.get("week")
        if week:
            filtered_food, summ1 = food_week(food_list, week)
            return render_template(
                "index.html",
                food_list=filtered_food,
                limit_calories=limit_calories,
                summ=summ1,
                food_stats=food_stats,
                food_names=food_names,
                current_week=week,
                today=today
                )
    return render_template(
    "index.html", 
    food_list=food_list, 
    limit_calories=limit_calories, 
    summ=summ, food_stats=food_stats, 
    food_names=food_names, 
    current_week=current_week,
    today=today) 
if __name__ == "__main__":
    app.run(debug=True)
