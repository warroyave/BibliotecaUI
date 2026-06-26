import mysql.connector as mysql
import os
import sys
from mysql.connector import Error

conexion_global = None

def crear_conexion(usuario_bd, password_bd):
    global conexion_global

    try:
        # Conexión inicial al servidor MySQL
        conexion_temp = mysql.connect(
            host="localhost",
            user=usuario_bd,
            password=password_bd
        )

        cursor = conexion_temp.cursor()

        # Verificar si existe la base
        cursor.execute(
            "SHOW DATABASES LIKE 'sistema_bibliotecario'"
        )

        existe_bd = cursor.fetchone()

        # Si no existe, ejecutar script SQL
        if not existe_bd:
            print("⚠️ La base de datos no existe.")
            print("⚠️ Ejecutando script SQL...")

            resultado = ejecutar_script_sql(conexion_temp)

            print(resultado)

            if "❌" in resultado:
                return resultado
        else:
            print("✅ La base de datos ya existe.")

        cursor.close()
        conexion_temp.close()

        # Ahora sí conectarse a la base
        conexion_global = mysql.connect(
            host="localhost",
            user=usuario_bd,
            password=password_bd,
            database="sistema_bibliotecario"
        )

        if conexion_global.is_connected():
            return "✅ Conexión exitosa"

        return "❌ No fue posible conectar"

    except Error as e:
        return f"❌ Error: {e}"
    
def obtener_ruta_recurso(nombre_archivo):
    if getattr(sys, 'frozen', False):
        posibles_rutas = [
            os.path.dirname(sys.executable),
            os.path.join(os.path.dirname(sys.executable), "_internal")
        ]

        for ruta in posibles_rutas:
            archivo = os.path.join(ruta, nombre_archivo)

            if os.path.exists(archivo):
                return archivo

        return os.path.join(
            os.path.dirname(sys.executable),
            nombre_archivo
        )

    return os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        nombre_archivo
    )

def ejecutar_script_sql(conexion):
    try:
        ruta_sql = obtener_ruta_recurso("Script_Base_de_Datos.sql")

        print(f"Ruta SQL: {ruta_sql}")

        if not os.path.exists(ruta_sql):
            return f"❌ Archivo SQL no encontrado: {ruta_sql}"

        with open(ruta_sql, "r", encoding="utf-8") as archivo:
            script_sql = archivo.read()

        cursor = conexion.cursor()

        comandos = script_sql.split(";")

        for comando in comandos:
            comando = comando.strip()

            if comando:
                print(f"Ejecutando: {comando[:50]}...")
                cursor.execute(comando)

        conexion.commit()
        cursor.close()

        return "✅ Script SQL ejecutado correctamente"

    except Exception as e:
        return f"❌ Error ejecutando script SQL: {e}"