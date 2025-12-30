import mysql.connector

def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Vicky@25",   # add your MySQL password
        database="student_db"
    )
    return connection
