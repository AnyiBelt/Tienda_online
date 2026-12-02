 import os 
 from dotenv import load_dotenv 
 
load_dotenv()
 
DB_HOST = os.getenv("DB\_HOST", "localhost") 
DB_PORT = os.getenv("DB\_PORT", "3306") 
DB_USER = os.getenv("DB\_USER") 
DB_PASSWORD = os.getenv("DB\_PASSWORD") 
DB_NAME = os.getenv("DB\_NAME")