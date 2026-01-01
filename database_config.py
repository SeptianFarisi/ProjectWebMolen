import mysql.connector
from mysql.connector import Error

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="xxxxxxx", # => youre password mysql
            database="xxxxxxx", # => youre database
            port=3306, # => port default
            use_pure=True, # => opsional
            connection_timeout=5
        )
        return connection
    except Error as e:
        print("ERROR MYSQL:", e)
        return None
