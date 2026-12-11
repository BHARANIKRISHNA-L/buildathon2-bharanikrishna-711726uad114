"""
🟢 EASY · Exercise S1: Greeter
Task: a name box + a language dropdown (English / Tamil / Hindi).
      The button shows a greeting in the chosen language.

1. TYPE the code from 03-PRACTICE.md, Exercise S1, below this box. Typing it (not pasting) is how you learn.
2. Run it (terminal in the practice/streamlit folder):
       streamlit run s1_greeter.py
3. "Your turn": make the change from the guide, so this file shows YOUR work.
4. Push your practice (see the end of 03-PRACTICE.md).
"""
# Type the code from the guide here (start with: import streamlit as st).
import streamlit as st

st.title("👋 Greeter")

greetings = {"English": "Hello", "Tamil": "Vanakkam", "Hindi": "Namaste"}

name = st.text_input("Your name")
language = st.selectbox("Language", list(greetings.keys()))

if st.button("Greet me"):
    if name:
        st.success(f"{greetings[language]}, {name}! 🙏")
    else:
        st.warning("Please type your name first.")

