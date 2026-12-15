import streamlit as st

name = st.text_input("Name")

if "increase_count" not in st.session_state:
    st.session_state.increase_count = 0

if "decrease_count" not in st.session_state:
    st.session_state.decrease_count = 0

if st.button("Increase"):
    st.session_state.increase_count += 1

if st.button("Decrease"):
    st.session_state.decrease_count -= 1

st.write("Current name:", name)
st.write("Increase count:", st.session_state.increase_count)
st.write("Decrease count:", st.session_state.decrease_count)
