import mysql.connector as SQLC
from logs import logging

def databaseConfig():
    db_config = SQLC.connect(
        host = "localhost",
        user = "root",
        password = "root",
        database = "exam_portal"
    )
    logging.info("App connected to Database Successfully")
    return db_config
