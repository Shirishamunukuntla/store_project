import mysql.connector

def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Shirisha@5456",
        database="store_management"
    )
    return conn