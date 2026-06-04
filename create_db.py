import MySQLdb
import os
from dotenv import load_dotenv

load_dotenv()

db_name = os.getenv('DB_NAME', 'writesphere_db')
db_user = os.getenv('DB_USER', 'root')
db_password = os.getenv('DB_PASSWORD', '')
db_host = os.getenv('DB_HOST', '127.0.0.1')

try:
    db = MySQLdb.connect(host=db_host, user=db_user, passwd=db_password)
    cursor = db.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
    print(f"Database '{db_name}' created or already exists.")
    db.close()
except Exception as e:
    print(f"Error: {e}")
