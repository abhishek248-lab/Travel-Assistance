import asyncio
import pymysql
from dotenv import load_dotenv
import os


load_dotenv(r"C:\Users\ABHISHEK\Documents\Travel-Assistance\.venv\.env")
db_name = os.getenv("database")
table_name = os.getenv("table")
conversations_table = os.getenv("conversations")
password= os.getenv("password")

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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS `conversations` (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            thread_id VARCHAR(255) NOT NULL,
            title VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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

    return user_info




async def create_thread_id(chat_info):
    
    connection = get_connection()
    cursor = connection.cursor()

    query = f"""
            INSERT INTO {conversations_table} (user_id, thread_id, title)
            VALUES (%(user_id)s, %(thread_id)s, %(title)s)
    """

    result = cursor.execute(query, chat_info)
    connection.commit()
    cursor.close()
    connection.close()

    if not result:
        {"result": False}
    
    return {"result": True}


async def get_thread_id(user_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    query = f"""
               SELECT thread_id,title FROM {conversations_table} WHERE user_id = %s
           """
    
    cursor.execute(query, (user_id,))
    result = cursor.fetchall()
    
    connection.commit()
    cursor.close()
    connection.close()

    return result

