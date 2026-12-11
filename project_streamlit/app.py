import random
import string
import streamlit as st

st.set_page_config(page_title="Password Generator", page_icon="🔐")

st.title("🔐 Password Generator")
st.write("Customize your settings below to generate a secure password.")

# Settings
length = st.slider("Password Length", min_value=6, max_value=32, value=12)
use_numbers = st.checkbox("Include Numbers (0-9)", value=True)
use_symbols = st.checkbox("Include Symbols (!@#$)", value=True)

# Generate Password
if st.button("Generate Password"):
    characters = string.ascii_letters
    if use_numbers:
        characters += string.digits
    if use_symbols:
        characters += "!@#$%^&*"

    password = "".join(random.choice(characters) for _ in range(length))

    st.code(password, language="text")

    # Strength indicator
    if length >= 12 and use_numbers and use_symbols:
        st.success("Strength: Strong")
    elif length >= 8:
        st.warning("Strength: Medium")
    else:
        st.error("Strength: Weak")
        