import streamlit as st

st.title("Ops Console")
st.write("This app monitors real repository data.")

st.title("widgets - text_input, Button, slider usage")
name = st.text_input("Your name")

if st.button("Scan Now"):
    st.write("Scanning...")

st.slider("slider", 10,65,10,20)

if "count" not in st.session_state:
    st.session_state.count = 0

if st.button("Add one"):
    st.session_state.count += 1
st.write(st.session_state.count)
st.write("Total: ", st.session_state.count)

if "score" not in st.session_state:
    st.session_state.score = 0

if st.button("Add 5 points"):
    st.session_state.score += 5

if st.button("Reset"):
    st.session_state.score = 0
st.write("Score: ", st.session_state.score)

agree = st.checkbox("Agree to T&C")

if agree:
    st.write("You agreed to the terms and conditions.")
else: 
    st.write("You should agree to the terms and conditions.")

