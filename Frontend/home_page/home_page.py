import streamlit as st
import time, requests
from streamlit_lottie import st_lottie



st.set_page_config(
    page_title="Travel Assistance",
    page_icon = "✈️",
    layout = "wide",
    initial_sidebar_state="expanded"
)

with st.sidebar:
    st.title("Travel Assistant")
    st.divider()

    
    if st.button("New Chat", width="stretch"):
        st.session_state.messages= [] 
    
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
    

    with st.chat_message("assistant"):
        response = "Hello! How can I help you plan your journey?"
        st.markdown(response)
    

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })



if len(st.session_state.messages) == 0 :

    left,center,right = st.columns([1,3,1])
    with center:

        res = requests.get("https://lottie.host/b574cd53-5ca4-4ccb-81a6-949eca99a2b5/RPkdaJrKQc.json")
        success_animation = res.json()
        st_lottie(success_animation,height=170,loop=True,key="login_success_final")

        st.title("Hi! How Can I Help You Today?",text_alignment = "center")
        st.caption("Plan smarter and travel better with your AI-powered travel assistant. Search for flights and trains, explore hotel recommendations, discover exciting destinations, and generate personalized itineraries — all in one place, with intelligent assistance at every step of your journey.", text_alignment="center")
    
    st.space("large")
 
    col1, col2 = st.columns(2)

    with col1:
        if st.button("✈️ Flight Searches", width="stretch"):
            prompt = "Search for flights"

        if st.button("🚆 Train Searches", width="stretch"):
            prompt = "Search for trains"

    with col2:
        if st.button("🏨 Hotel Recommendations", width="stretch"):
            prompt = "Recommend hotels"

        if st.button("🗺️ Travel Itineraries", width="stretch"):
            prompt = "Create a travel itinerary"

