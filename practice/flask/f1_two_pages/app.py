"""
🟢 EASY · Exercise F1: Two pages
Task: pages / and /about, each with a link to the other.

1. TYPE the two routes from 03-PRACTICE.md, Exercise F1, in the marked place below.
2. Run it (terminal in the practice/flask/f1_two_pages folder):
       python app.py
   Then open http://127.0.0.1:8000 . Stop with Ctrl+C.
3. "Your turn": make the change from the guide, so this file shows YOUR work.
4. Push your practice (see the end of 03-PRACTICE.md).
"""
from flask import Flask

app = Flask(__name__)


# Type the two routes (home and about) from the guide here.
@app.route("/")
def home():
    return "<h1>Home</h1><p>Welcome!</p><a href='/about'>About me</a>"


@app.route("/about")
def about():
    return "<h1>About</h1><p>I am learning Flask.</p><a href='/'>Home</a>"

if __name__ == "__main__":
    app.run(debug=True, port=8000)