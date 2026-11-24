import streamlit as st
import requests,os,re
from dotenv import load_dotenv
from streamlit_lottie import st_lottie


def create_account():
    
    st.set_page_config(
        page_title = "Create_Account",
        page_icon="👤",
        layout="wide"
    )

    st.title("Create Account")
    st.divider()
    st.subheader("Personal Information")

    left,right = st.columns([1,2])
    with left:
        with st.form("create_account"):
            full_name = st.text_input(
                "Full Name",
                placeholder="Enter your full name"
            )
            email = st.text_input(
                "Email Address",
                placeholder="Enter your email address"
            )
            password = st.text_input(
                "Password",
                placeholder="Enter your password"
            )
            phone_number = st.text_input(
                "Phone Number",
                placeholder = "Enter your phone number"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )
            if submitted:
                pattern = r"^[a-z0-9._%+-]+@?[a-z0-9.-]+\.[a-z]{2,}$"
                if not re.fullmatch(pattern,email) :
                    st.error("Please enter correct email")
                elif not (password and password and phone_number):
                    st.error("Please enter correct Information")
                else :
                    response = requests.post(
                         os.getenv("create_account"),
                         json = {
                            "full_name" : full_name,
                            "email" : email,
                            "password" : password,
                            "phone_number" : phone_number
                         }
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data["create_account"]:
                            st.switch_page("account/login.py")

    with right:
        res1 = requests.get("https://lottie.host/04df3662-72a3-4d69-8f75-0d4f00b9d63f/yRhYi1bZQH.json")
        success_animation = res1.json()
        st_lottie(success_animation,height=450,loop=True,key="login_success")
        
create_account()