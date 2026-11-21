import streamlit as st

login = st.Page("account/login.py", title="Login")
home = st.Page("home_page/home_page.py", title="Home")
create_account = st.Page("account/create_account.py",title ="Create_Account")

pg = st.navigation([login, home,create_account],
                   position="hidden"
                  )

pg.run()