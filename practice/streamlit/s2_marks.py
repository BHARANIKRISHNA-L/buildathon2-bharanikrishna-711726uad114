"""
🟡 MEDIUM · Exercise S2: Marks table
Task: three number inputs (Maths, Physics, Chemistry).
      Show the AVERAGE with st.metric, and a BAR CHART of the marks.

There is NO solution for this one: you write it. The starter code below already runs.
Do the TODOs one at a time, and save + check the browser after each one.

Run it (terminal in the practice/streamlit folder):
    streamlit run s2_marks.py

Stuck? Ask your AI tutor: "I'm on TODO 2 of practice S2. Give me one hint, not the answer."
"""
import streamlit as st

st.title("📊 Marks Table")

col1, col2, col3 = st.columns(3)
maths = col1.number_input("Maths", min_value=0, max_value=100, value=98)
physics = col2.number_input("Physics", min_value=0, max_value=100, value=99)
chemistry= col3.number_input("Chemistry", min_value=0, max_value=100, value=100)
avg =( maths+physics+chemistry) /3
st.metric("Average" ,f"{avg:.1f}")
data = {"Subject": ["Maths", "Physics", "Chemistry"],"Marks": [98,99,100]}
st.bar_chart(data, x="Subject", y="Marks")
# TODO 1: make two more number inputs: physics in col2, chemistry in col3.
#   Hint: copy the maths line above, then change the variable name, the column and the label.

# TODO 2: calculate the average of the three marks.
#   Hint: add the three variables together, then divide by 3. Store it in a variable called average.

# TODO 3: show the average with st.metric.
#   Hint: st.metric("Average", ...). For 1 decimal place use the f-string f"{average:.1f}".

# TODO 4: show a bar chart of the three marks.
#   Hint: make a dictionary with two lists:
#         data = {"Subject": ["Maths", "Physics", "Chemistry"], "Marks": [ ...your 3 variables... ]}
#         then: st.bar_chart(data, x="Subject", y="Marks")

# TODO 5 (extra): if the average is 75 or more, show st.success("🏆 Distinction!").
