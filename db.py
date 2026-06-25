import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="motorpedia-nonprod.cpakacaey7us.ap-south-1.rds.amazonaws.com",
        user="motorpedia_dev_readonly",
        password="motorPedi@365",
        database="motorpedia_dev"
    )