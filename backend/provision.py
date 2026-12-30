"""Provision only a new project database and a new localhost account."""
from getpass import getpass
from pathlib import Path
from dotenv import dotenv_values
import pymysql

config = dotenv_values(Path(__file__).with_name(".env"))
with pymysql.connect(host="localhost", port=3306, user="root",
                     password=getpass("Local MySQL administrator password: ")) as connection:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM mysql.user WHERE User='resume_app'")
        if cursor.fetchone():
            raise SystemExit("Existing resume_app account detected. No changes made.")
        cursor.execute("CREATE DATABASE ai_resume_analyzer CHARACTER SET utf8mb4")
        cursor.execute("CREATE USER 'resume_app'@'localhost' IDENTIFIED BY %s", (config["DB_PASSWORD"],))
        cursor.execute("GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, DROP, INDEX, REFERENCES "
                       "ON ai_resume_analyzer.* TO 'resume_app'@'localhost'")
