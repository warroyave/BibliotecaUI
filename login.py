import conexionBD
from mysql.connector import Error
import bcrypt


def registro_user(usuario, password):

    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return "⚠️ No hay conexión activa"

    cursor = conexionBD.conexion_global.cursor()

    try:
        cursor.execute(
            "SELECT usuario FROM login WHERE usuario = %s",
            (usuario,)
        )

        resultado = cursor.fetchone()

        if resultado:
            return "❌ Usuario ya registrado"

        password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        sql = """
        INSERT INTO login (usuario, password_hash)
        VALUES (%s, %s)
        """

        cursor.execute(sql, (usuario, password_hash))

        conexionBD.conexion_global.commit()

        return "✅ Usuario registrado correctamente"

    except Error as e:
        return f"❌ Error: {e}"

    finally:
        cursor.close()

def ingreso(usuario, password):

    if conexionBD.conexion_global is None or \
       not conexionBD.conexion_global.is_connected():
        return "⚠️ No hay conexión activa"

    cursor = conexionBD.conexion_global.cursor()

    try:

        sql = """
        SELECT password_hash
        FROM login
        WHERE usuario = %s
        """
        cursor.execute(sql, (usuario,))
        resultado = cursor.fetchone()

        if resultado:

            hash_guardado = resultado[0]

            if bcrypt.checkpw(
                password.encode("utf-8"),
                hash_guardado.encode("utf-8")
            ):

                return "✅ Login correcto"

            return "❌ Contraseña incorrecta"

        return "❌ Usuario no encontrado"

    except Error as e:
        return f"❌ Error: {e}"

    finally:
        cursor.close()

def cambiar_password(usuario, password_actual, nueva_password):

    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return "⚠️ No hay conexión activa"

    cursor = conexionBD.conexion_global.cursor()

    try:

        cursor.execute(
            "SELECT password_hash FROM login WHERE usuario = %s",
            (usuario,)
        )

        resultado = cursor.fetchone()

        if not resultado:
            return "❌ Usuario no encontrado"

        hash_guardado = resultado[0]

        if bcrypt.checkpw(
            password_actual.encode("utf-8"),
            hash_guardado.encode("utf-8")
        ):

            nuevo_hash = bcrypt.hashpw(
                nueva_password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            cursor.execute(
                """
                UPDATE login
                SET password_hash = %s
                WHERE usuario = %s
                """,
                (nuevo_hash, usuario)
            )

            conexionBD.conexion_global.commit()

            return "✅ Contraseña actualizada"

        return "❌ Contraseña actual incorrecta"

    except Error as e:
        return f"❌ Error: {e}"

    finally:
        cursor.close()
