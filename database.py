import os 
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv 

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost") 
DB_PORT = os.getenv("DB_PORT", "3306") 
DB_USER = os.getenv("DB_USER","root") 
DB_PASSWORD = os.getenv("DB_PASSWORD","") 
DB_NAME = os.getenv("DB_NAME","tienda_db")

def obtener_conexion():
    try: 
        conexion = mysql.connector.connect( 
            host=DB_HOST, 
            port=int(DB_PORT), 
            user=DB_USER, 
            password=DB_PASSWORD, 
            database=DB_NAME 
        ) 
        if conexion.is_connected(): 
            return conexion 
    except Error as e: 
        print(f"Error al conectar con MySQL: {e}") 
        return None

