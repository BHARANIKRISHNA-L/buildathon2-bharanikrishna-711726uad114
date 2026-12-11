"""
🔴 HARD · Exercise F3: Favourite food form
Task: a page with a form asking for your favourite food.
      After you submit, it shows "Nice, biryani is tasty!". It uses a TEMPLATE.

1. Copy app.py from 03-PRACTICE.md, Exercise F3, into this file, below this box.
2. Copy food.html from the guide into templates/food.html (the templates folder is already here).
3. Read "How it works" in the guide.
4. Run it (terminal in the practice/flask/f3_food_form folder):
       python app.py
   Then open http://127.0.0.1:8000 . Stop with Ctrl+C.
5. "Your turn": add the meal dropdown from the guide, so these files show YOUR work.
6. Push your practice (see the end of 03-PRACTICE.md).
"""
# Put the code from the guide here (start with: from flask import ...).
from flask import Flask, render_template, request

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():
    food = None
    if request.method == "POST":
        food = request.form.get("food", "").strip()
    return render_template("food.html", food=food)


if __name__ == "__main__":
    app.run(debug=True, port=8000)
