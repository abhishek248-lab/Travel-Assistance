import streamlit as st

login = st.Page("account/login.py",url_path="login")
home_page = st.Page("home_page/home_page.py",url_path="home_page")
create_account = st.Page("account/create_account.py",url_path="create_account")


pg = st.navigation([login, home_page, create_account], position="hidden")
pg.run()

