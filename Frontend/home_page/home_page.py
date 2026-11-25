import streamlit as st
import time
import requests



st.set_page_config(
    page_title="Travel Assistance",
    page_icon = "✈️",
    layout = "wide",
    initial_sidebar_state="expanded"
)

with st.sidebar:
    st.title("✈️ Travel Assistant")
    st.write("Your Personal AI Travel Assistance")

    st.divider()

    
    if st.button("New Chat", use_container_width = True):
        st.session_state.messages= [] 
        st.rerun()
    
    with st.expander("Recent Chats", expanded=False):
        st.write("✈️ Flight Search")
        st.write("🏨 Hotel Search")
        st.write("🚆 Train Search")
        st.write("📋 Booking History")

if "messages" not in st.session_state:
    st.session_state.messages = []

prompt = st.chat_input("Plan Your Next Trip")  

if prompt:
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.messages.append({
        "role" : "user",
        "content": prompt
    })
    
    time.sleep(1)

    with st.chat_message("assistant"):
        response = "Hello! How can I help you plan your journey?"
        st.markdown(response)
    

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })



if len(st.session_state.messages) == 0 :

    col1, col2 = st.columns(2)

    with col1:
        if st.button("✈️ Flight Searches", use_container_width=True):
            prompt = "Search for flights"

        if st.button("🚆 Train Searches", use_container_width=True):
            prompt = "Search for trains"

    with col2:
        if st.button("🏨 Hotel Recommendations", use_container_width=True):
            prompt = "Recommend hotels"

        if st.button("🗺️ Travel Itineraries", use_container_width=True):
            prompt = "Create a travel itinerary"






