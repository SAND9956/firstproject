import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="churn_app",
    password="Churn@12345",
    database="customer_churn_db"
)

print("MySQL Database Connected Successfully!")

conn.close()