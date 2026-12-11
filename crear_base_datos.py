"""Crea la base de datos MySQL indicada en .env si todavía no existe (usado por iniciar_proyecto.bat)."""
import os
import sys
from pathlib import Path

import MySQLdb
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")
nombre = os.getenv("MYSQL_DATABASE", "odd_atelier_vet")
try:
    conexion = MySQLdb.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        passwd=os.getenv("MYSQL_PASSWORD", ""),
    )
except MySQLdb.OperationalError as error:
    print(f"[ERROR] No se pudo conectar a MySQL: {error}")
    print("Revisa que MySQL (Laragon o Docker) esté encendido y que los datos de .env sean correctos.")
    sys.exit(1)
cursor = conexion.cursor()
cursor.execute(
    f"CREATE DATABASE IF NOT EXISTS `{nombre}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
)
conexion.close()
print(f"Base de datos '{nombre}' lista.")
