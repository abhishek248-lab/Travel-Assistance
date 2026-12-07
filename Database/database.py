import asyncio
import pymysql
from dotenv import load_dotenv
import os


load_dotenv(r"C:\Users\ABHISHEK\Documents\Travel-Assistance\.venv\.env")
db_name = os.getenv("database")
table_name = os.getenv("table")
password= os.getenv("password")
chats = os.getenv("table1")

def get_connection():
    return pymysql.connect(
        host="127.0.0.1",
        user="root",
        password=password,
        database=db_name
    )


async def create_db_and_tables():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{table_name}`")

    connection.commit()
    cursor.close()
    connection.close()

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS `{table_name}` (
            id INT AUTO_INCREMENT PRIMARY KEY,
            full_name VARCHAR(100) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            phone_number VARCHAR(15),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ON UPDATE CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    cursor.close()
    connection.close()


async def create_user(user_details):
    connection = get_connection()
    cursor = connection.cursor()

    query = f"""
        INSERT INTO {table_name} (full_name, email, password, phone_number)
        VALUES (%(full_name)s, %(email)s, %(password)s, %(phone_number)s)
    """

    cursor.execute(query, user_details)
    connection.commit()
    cursor.close()
    connection.close()

    return {"result": "success"}


async def get_user_by_email(email):

    connection = get_connection()
    cursor = connection.cursor()

    query = f"""
            SELECT * FROM {table_name} WHERE
            email=%s
    """

    cursor.execute(query, (email,))
    user_info = cursor.fetchone()

    connection.commit()
    cursor.close()
    connection.close()

    if not user_info:
        return None

    return user_info



async def add_conversations(conversations):
    
    connection = get_connection()
    cursor = connection.cursor()

    query = f"""
            INSERT INTO {chats} (thread_id,user_id,conversation_data)
            VALUES (%(thread_id)s,%(user_id)s,%(conversation_data)s) 
    """

    cursor.execute(query,conversations)
    connection.commit()
    cursor.close()
    connection.close()

    return {
        "chat_added" : True
    }


async def get_conversation(thread_id,user_id):

    connection = get_connection()
    cursor = connection.cursor()

    query = f"""
             SELECT * FROM {chats} WHERE thread_id = %s and user_id = %s
    """

    cursor.execute(query,(thread_id,),(user_id,))
    chat_info = cursor.fetchone()
    
    connection.commit()
    cursor.close()
    connection.close()

    return chat_info
    