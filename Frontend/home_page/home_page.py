import streamlit as st
import time, requests,io,whisper
import soundfile as sf
import numpy as np
from streamlit_lottie import st_lottie
from dotenv import load_dotenv
import uuid,os
from streamlit_cookies_controller import CookieController



load_dotenv(r"C:\Users\ABHISHEK\Documents\Travel-Assistance\.venv\.env")
cookies = CookieController()
token = cookies.get("access_token")


def create_homepage():

    st.set_page_config(
        page_title="Travel Assistance",
        page_icon = "✈️",
        layout = "wide",
        initial_sidebar_state="expanded"
    )
    
    
    if "conversations" not in st.session_state:
        st.session_state.conversations = {}

    if "thread_id" not in st.session_state:
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.conversations[st.session_state.thread_id] = {
            "messages": []
        }
    
    if "curr_thread_id" not in st.session_state:
        st.session_state.curr_thread_id = st.session_state.thread_id

    if "audio_key" not in st.session_state:
        st.session_state.audio_key = 0

    if "new_message" not in st.session_state: 
        st.session_state.new_message=True

    with st.sidebar:
        st.title("Travel Assistant")
        st.divider()

        if st.button("New Chat", width="stretch"): 
            st.session_state.audio_key += 1
            new_thread_id = str(uuid.uuid4())
            st.session_state.curr_thread_id = new_thread_id
            st.session_state.conversations[new_thread_id] = {
                "messages" : []
            }
            st.session_state.new_message = True



        with st.expander("Recent Chats", expanded=False):
            recent_chats = requests.get(f"{os.getenv("recent_chats")}/{token}")
            chats = recent_chats.json()

            for key, value in chats.items():
                if st.button(value["title"], width="stretch", key=key):
                    st.session_state.curr_thread_id = key
                    st.session_state.conversations[key] = {
                        "messages": [
                            {
                                "role": "user" if value["chats"][i]["type"] == "human" else "assistant",
                                "content": value["chats"][i]["content"]
                                if isinstance(value["chats"][i]["content"], str)
                                else "".join(
                                    item["text"]
                                    for item in value["chats"][i]["content"]
                                    if item["type"] == "text"
                                )
                            }
                            for i in range(len(value["chats"]))
                            if value["chats"][i]["type"] in ["human", "ai"]
                            and (
                                value["chats"][i]["type"] == "human"
                                or value["chats"][i]["content"]
                            )
                        ]
                    }


    text = st.chat_input("Plan Your Next Trip") 
    audio = st.audio_input("Voice input", key=f"audio_{st.session_state.audio_key}", label_visibility="collapsed")

    st.markdown("""
    <style>
    div[data-testid="stElementContainer"]:has(div[data-testid="stAudioInput"]) {
        position: fixed !important;
        bottom: 50px !important;
        right: 30px !important;
        width: 40px !important;
        z-index: 999;
    }
    </style>
    """, unsafe_allow_html=True)



    curr_messages = st.session_state.conversations[st.session_state.curr_thread_id]["messages"]
    for message in curr_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = None
    if text:
        prompt = text
    
    
    elif audio:

        model = whisper.load_model("base")

        audio_data, sample_rate = sf.read(
            io.BytesIO(audio.getvalue())
        )
        audio_data = audio_data.astype(np.float32)
        prompt = model.transcribe(audio_data)["text"]


    if prompt :

        with st.chat_message("user"):
            
            st.markdown(prompt)
            st.session_state.conversations[st.session_state.curr_thread_id]["messages"].append({
                "role" : "user",
                "content": prompt
            })

            if st.session_state.new_message:

                res = requests.post(os.getenv("USER_CHAT"),
                                json={
                                    "user_prompt" : prompt,
                                    "token": token,
                                    "thread_id": st.session_state.curr_thread_id
                                })

                if res:
                    st.session_state.new_message = False
        

        with st.chat_message("assistant"):
            user_chat = st.session_state.conversations[st.session_state.curr_thread_id]["messages"][-1]["content"]
            base_url = os.getenv("info_request")
            url = f"{base_url}/{st.session_state.curr_thread_id}"
            response = requests.post(
                        url,
                        json = {
                            "user_prompt" : user_chat,
                            "token": token,
                            "thread_id": st.session_state.curr_thread_id
                        }
                )

            if response.status_code == 200:
                data = response.json()
                if data['valid_token']:
                    st.markdown(data['message'])
        
                    st.session_state.conversations[st.session_state.curr_thread_id]["messages"].append({
                        "role": "assistant",
                        "content": data['message']
                    })


    if len(st.session_state.conversations[st.session_state.curr_thread_id]["messages"]) == 0 :

        left,center,right = st.columns([1,3,1])
        with center:

            @st.cache_data
            def load_homepage_animation():
                res = requests.get("https://lottie.host/b574cd53-5ca4-4ccb-81a6-949eca99a2b5/RPkdaJrKQc.json")
                return res.json()

            st_lottie(load_homepage_animation(),height=170,loop=True,key="login_success_final")

            st.title("Hi! How Can I Help You Today?",text_alignment = "center")
            st.caption("Plan smarter and travel better with your AI-powered travel assistant. Search for flights and trains, explore hotel recommendations, discover exciting destinations, and generate personalized itineraries — all in one place, with intelligent assistance at every step of your journey.", text_alignment="center")
        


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


create_homepage()