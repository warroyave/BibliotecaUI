from mysql.connector import Error
import conexionBD


def registrar_libro(codigo, titulo, autor, cantidad):
    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return "⚠️ No hay conexión activa"
    cursor = conexionBD.conexion_global.cursor()

    try:
        sql = """
        INSERT INTO libros (codigo, titulo, autor, cantidad)
        VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (codigo.upper(), titulo, autor, int(cantidad)))
        conexionBD.conexion_global.commit()
        return "✅ Libro registrado correctamente"
    except Error as e:
        return f"❌ Error: {e}"
    finally:
        cursor.close()


def mostrar_libros():
    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return [["⚠️ No hay conexión activa"]]

    cursor = conexionBD.conexion_global.cursor()
    try:
        cursor.execute("""
        SELECT codigo, titulo, autor, cantidad, prestados,
               (cantidad - prestados) AS disponibles
        FROM libros
        WHERE estado_libro != 0
        """)
        return cursor.fetchall()
    except Error as e:
        return [[f"Error: {e}"]]
    finally:
        cursor.close()


def buscar_libro(codigo):
    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return [["⚠️ No hay conexión activa"]]
    cursor = conexionBD.conexion_global.cursor()

    try:
        sql = """
        SELECT codigo, titulo, autor, cantidad, prestados,
               (cantidad - prestados) AS disponibles
        FROM libros
        WHERE codigo = %s AND estado_libro != 0
        """
        cursor.execute(sql, (codigo.upper(),))
        libro = cursor.fetchall()
        return libro if libro else [["No encontrado", "", "", "", "", ""]]
    except Error as e:
        return [[f"Error: {e}"]]
    finally:
        cursor.close()


def eliminar_libro(codigo, confirmar):
    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return [["⚠️ No hay conexión activa"]]
    cursor = conexionBD.conexion_global.cursor()

    try:
        if confirmar != "Sí":
            return "❌ Operación cancelada por el usuario"

        cursor.execute("""
            UPDATE libros SET estado_libro = 0 WHERE codigo = %s
        """, (codigo.upper(),))
        conexionBD.conexion_global.commit()
        return "✅ Libro eliminado correctamente" if cursor.rowcount > 0 else "❌ Libro no encontrado"
    except Error as e:
        return f"❌ Error: {e}"
    finally:
        cursor.close()


def estadisticas():
    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return [["⚠️ No hay conexión activa"]]
    cursor = conexionBD.conexion_global.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM libros WHERE estado_libro != 0")
        total_libros = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(prestados) FROM libros WHERE estado_libro != 0")
        total_prestados = cursor.fetchone()[0] or 0

        cursor.execute("SELECT SUM(cantidad - prestados) FROM libros WHERE estado_libro != 0")
        total_disponibles = cursor.fetchone()[0] or 0

        cursor.execute("SELECT SUM(devueltos) FROM libros WHERE estado_libro != 0")
        total_devueltos = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT titulo, cantidad, prestados, devueltos, (cantidad - prestados) AS disponibles
            FROM libros WHERE estado_libro != 0
        """)
        detalle_libros = cursor.fetchall()

        tabla = [[t, c, p, d, disp] for t, c, p, d, disp in detalle_libros]

        resumen = f"""
📚 Total libros registrados: {total_libros}
📕 Total ejemplares prestados: {total_prestados}
📘 Total ejemplares devueltos: {total_devueltos}
📗 Total ejemplares disponibles: {total_disponibles}
"""
        return resumen, tabla
    except Error as e:
        return f"❌ Error al realizar la consulta: {e}", []
    finally:
        cursor.close()


def prestar_libros(codigo, cantidad_prestamo):
    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return [["⚠️ No hay conexión activa"]]
    cursor = conexionBD.conexion_global.cursor()

    if cantidad_prestamo is None or cantidad_prestamo <= 0:
        return "⚠️ Ingresa una cantidad válida."

    try:
        cursor.execute("SELECT titulo, cantidad, prestados FROM libros WHERE codigo = %s", (codigo.upper(),))
        libro = cursor.fetchone()
        if not libro:
            return "❌ El código ingresado no existe."

        titulo, cantidad, prestados = libro
        disponibles = cantidad - prestados

        if cantidad_prestamo > disponibles:
            return f"⚠️ No puedes prestar {cantidad_prestamo}. Solo hay {disponibles} disponibles."

        cursor.execute("UPDATE libros SET prestados = prestados + %s WHERE codigo = %s",
                       (cantidad_prestamo, codigo.upper()))
        conexionBD.conexion_global.commit()
        return f"✅ Préstamo realizado: {cantidad_prestamo} ejemplares de '{titulo}'."
    except Error as e:
        return f"❌ Error: {e}"
    finally:
        cursor.close()


def devolver_libros(codigo, cantidad_devolucion):
    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return [["⚠️ No hay conexión activa"]]
    cursor = conexionBD.conexion_global.cursor()
    try:
        cursor.execute("SELECT titulo, cantidad, prestados FROM libros WHERE codigo = %s", (codigo.upper(),))
        libro = cursor.fetchone()
        if not libro:
            return "❌ El código ingresado no existe."

        titulo, cantidad, prestados = libro
        if cantidad_devolucion > prestados:
            return f"❌ No puedes devolver {cantidad_devolucion}. Solo hay {prestados} prestados."

        cursor.execute("""
            UPDATE libros
            SET prestados = prestados - %s, devueltos = devueltos + %s
            WHERE codigo = %s
        """, (cantidad_devolucion, cantidad_devolucion, codigo.upper()))
        conexionBD.conexion_global.commit()
        return f"✅ Devolución realizada: {cantidad_devolucion} ejemplares de '{titulo}'."
    except Error as e:
        return f"❌ Error: {e}"
    finally:
        cursor.close()


def actualizar_libro(codigo, titulo, autor, cantidad):
    if conexionBD.conexion_global is None or not conexionBD.conexion_global.is_connected():
        return [["⚠️ No hay conexión activa"]]
    cursor = conexionBD.conexion_global.cursor()
    try:
        codigo = codigo.strip().upper()
        cursor.execute("SELECT titulo, autor, cantidad FROM libros WHERE codigo = %s AND estado_libro = 1", (codigo,))
        libro = cursor.fetchone()
        if not libro:
            return "❌ El código ingresado no existe."

        titulo = titulo.strip() if titulo else libro[0]
        autor = autor.strip() if autor else libro[1]
        cantidad = int(cantidad) if cantidad else libro[2]

        cursor.execute("""
            UPDATE libros SET titulo=%s, autor=%s, cantidad=%s WHERE codigo=%s
        """, (titulo, autor, cantidad, codigo))
        conexionBD.conexion_global.commit()
        return "✅ Libro actualizado correctamente." if cursor.rowcount > 0 else "⚠️ No se realizaron cambios."
    except Error as e:
        return f"❌ Error: {e}"
    finally:
        cursor.close()
