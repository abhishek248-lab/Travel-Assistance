import streamlit as st
import requests,os,re,time
from dotenv import load_dotenv
from streamlit_lottie import st_lottie
from streamlit_cookies_controller import CookieController


load_dotenv(r"C:\Users\ABHISHEK\Documents\Travel-Assistance\.venv\.env")
cookies = CookieController()

if st.session_state.get("logged_in"):
    st.switch_page("home_page/home_page.py")


def login_page():

    st.set_page_config(
        page_title = "LogIn | Travel Assistant",
        page_icon="✈️",
        layout = "wide"
    )

    left,right = st.columns([2,1],gap='large')

    with left:

        st.title("✈️ AI Travel Assistance")
        st.header ("Your Journey starts Here!")
        
        st.write(
            "Discover destinations, plan your trips, "
            "explore travel options and experience "
            "smarter journeys with your AI travel assistant."
        )

        st.write("🌍 Explore More. Plan Smarter. Travel Better.")

        res1 = requests.get("https://lottie.host/4cfebc66-7c73-41ec-a202-211d42950f0a/wR0VZXK77p.json")
        success_animation = res1.json()
        st_lottie(success_animation,height=400,loop=True,key="login_success_anim")
    
    with right:
        with st.form("sign in to continue your journey."):
            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                placeholder = "Enter your password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width = True
            )
            
            if submitted:
                pattern = r"^[a-z0-9._%+-]+@?[a-z0-9.-]+\.[a-z]{2,}$"
                if not re.fullmatch(pattern,email) :
                    st.error("Please enter correct email")

                elif not password:
                    st.error("Please enter your password")

                else:
                    response = requests.post(
                        os.getenv("backend_login"),
                        json = {
                            "email" : email,
                            "password" : password
                        }
                    )
                    if response.status_code == 200:
                        data = response.json()
                        if data["logged_in"]:
                            st.session_state["access_token"] = data["access_token"]
                            cookies.set("access_token", data["access_token"])                        
                            st.session_state["success_animation"] = True

                    else:
                       st.error("Invalid email or password")
            
        if st.button("Create an Account", use_container_width=True):
            st.switch_page("account/create_account.py") 
        
        if st.session_state.get("success_animation"):
            res = requests.get("https://assets4.lottiefiles.com/packages/lf20_diew1r9h.json")
            success_animation = res.json()
            st_lottie(success_animation,height=200,loop=False,key="login_success_final")
            st.success("Login Successful! 🎉")
            time.sleep(2)

            st.session_state["logged_in"] = True
            st.switch_page("home_page/home_page.py")
        
        
login_page() 

