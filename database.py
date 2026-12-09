import mysql.connector
from mysql.connector import Error


def get_connection():

    try:

        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="12345",
            database="student_management_system"
        )

        print("Database connected successfully!")

        return connection

    except Error as e:

        print("Database Connection Error:", e)

        return None