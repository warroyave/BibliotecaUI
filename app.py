import gradio as gr
import warnings
import conexionBD
import sys
import os
from mysql.connector import Error
from login import cambiar_password
from login import (registro_user, ingreso, cambiar_password)
from crud_libros import (
    registrar_libro, mostrar_libros, buscar_libro, eliminar_libro,
    estadisticas, prestar_libros, devolver_libros, actualizar_libro
)



if getattr(sys, 'frozen', False):
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")

    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")

warnings.filterwarnings("ignore", category=DeprecationWarning)

# ======================================================
# LOGIN BASE DE DATOS
# ======================================================

def validar_conexion():
    if conexionBD.conexion_global and conexionBD.conexion_global.is_connected():
        print("✅ Conexión activa a la base de datos")
    else:
        print("❌ No hay conexión activa")

# ======================================================
# LOGIN
# ======================================================
def login_sistema(usuario, password):
    resultado = ingreso(usuario, password)

    if resultado.startswith("✅"):
        return (
            resultado,
            gr.update(visible=False),
            gr.update(visible=True),
            "",
            ""
        )

    return (
        resultado,
        gr.update(visible=True),
        gr.update(visible=False),
        "",
        ""
    )

# ======================================================
# REGISTRO DE USUARIO
# ======================================================

def registrar_usuario_ui(usuario, password):
    resultado = registro_user(usuario, password)

    return (
        resultado,
        "",
        ""
    )
# ======================================================
# FUNCIÓN SALIR
# ======================================================

def salir():
    return (
        "🚪 Has salido del sistema. Ingresa nuevamente.",
        gr.update(visible=True),
        gr.update(visible=False)
    )
 
# ======================================================
# APP
# ======================================================

with gr.Blocks(title="Sistema Bibliotecario") as app:
    gr.Markdown("# 📚 Sistema Bibliotecario")

    # ======================================================
    # CONEXION
    # ======================================================
    with gr.Column(visible=True) as conexion_panel:
        gr.Markdown("## 🔌 Conexión a la Base de Datos")

        usuario_bd = gr.Textbox(label="Usuario BD")
        password_bd = gr.Textbox(
            label="Contraseña BD",
            type="password"
        )

        boton_conectar = gr.Button("Conectar")
        salida_conexion = gr.Textbox(label="Resultado")

    # ======================================================
    # PANEL DEL LOGIN
    # ======================================================
    with gr.Column(visible=False) as login_panel:
        gr.Markdown("## 🔑 Inicio de Sesión")

        with gr.Tabs():

            # ==========================================
            # LOGIN
            # ==========================================
            with gr.Tab("Iniciar Sesión"):

                usuario_login = gr.Textbox(
                    label="Usuario"
                )

                password_login = gr.Textbox(
                    label="Contraseña",
                    type="password"
                )

                boton_login_sesion = gr.Button(
                    "Ingresar"
                )

                salida_login_sesion = gr.Textbox(
                    label="Resultado"
                )

            # ==========================================
            # REGISTRO
            # ==========================================
            with gr.Tab("Registrar Usuario"):

                usuario_nuevo = gr.Textbox(
                    label="Nuevo usuario"
                )

                password_nuevo = gr.Textbox(
                    label="Contraseña",
                    type="password"
                )

                boton_registrar_login = gr.Button(
                    "Crear Cuenta"
                )

                salida_registro_login = gr.Textbox(
                    label="Resultado"
                )


    # ======================================================
    # CONEXION A LA BASE DE DATOS
    # ======================================================
    def conectar_bd(usuario_bd, password_bd):
        resultado = conexionBD.crear_conexion(usuario_bd, password_bd)

        if "✅" in resultado:
            return (
                resultado,
                gr.update(visible=False),
                gr.update(visible=True),
                "",
                ""
            )

        return (
            resultado,
            gr.update(visible=True),
            gr.update(visible=False),
            "",
            ""
        )


    # ======================================================
    # SISTEMA PRINCIPAL
    # ======================================================
    with gr.Column(visible=False) as sistema_panel:
        gr.Markdown("## 📚 Panel Principal")

        with gr.Tabs():
    # ======================================================
    # REGISTRAR LIBRO
    # ======================================================
            with gr.Tab("Registrar Libro"):
                codigo = gr.Textbox(label="Código")
                titulo = gr.Textbox(label="Título")
                autor = gr.Textbox(label="Autor")
                cantidad = gr.Number(label="Cantidad")
                boton_guardar = gr.Button("Guardar")
                salida_guardar = gr.Textbox(label="Resultado")

                boton_guardar.click(
                    fn=registrar_libro,
                    inputs=[codigo, titulo, autor, cantidad],
                    outputs=salida_guardar
                )
    # ======================================================
    # BACTUALIZAR LIBRO
    # ======================================================
            with gr.Tab("Actualizar Libro"):
                codigo_actualizar = gr.Textbox(label="Código del libro")
                titulo_actualizar = gr.Textbox(label="Nuevo título (opcional)")
                autor_actualizar = gr.Textbox(label="Nuevo autor (opcional)")
                cantidad_actualizar = gr.Number(label="Nueva cantidad (opcional)", precision=0)
                # prestados_actualizar = gr.Number(label="Nuevos prestados (opcional)", precision=0)
                boton_actualizar = gr.Button("Actualizar")
                salida_actualizar = gr.Textbox(label="Resultado")

                boton_actualizar.click(
                    fn=actualizar_libro,   # tu función en Python que hace el UPDATE
                    inputs=[codigo_actualizar, titulo_actualizar, autor_actualizar, cantidad_actualizar],
                    outputs=salida_actualizar
                )

    # ======================================================
    # MOSTRAR LIBROS
    # ======================================================
            # Mostrar Libros
            with gr.Tab("Mostrar Libros"):
                boton_mostrar = gr.Button("Mostrar libros")
                tabla = gr.Dataframe(
                    headers=["Código", "Título", "Autor", "Cantidad", "Prestados", "Disponibles"]
                )
                boton_mostrar.click(fn=mostrar_libros, outputs=tabla)

    # ======================================================
    # BUSCAR LIBRO
    # ======================================================
            with gr.Tab("Buscar Libro"):
                codigo_busqueda = gr.Textbox(label="Código")
                boton_busqueda = gr.Button("Buscar")
                tabla_busqueda = gr.Dataframe(
                    headers=["Código", "Título", "Autor", "Cantidad", "Prestados", "Disponibles"]
                )
                boton_busqueda.click(fn=buscar_libro, inputs=codigo_busqueda, outputs=tabla_busqueda)

    # ======================================================
    # ELIMINAR LIBRO
    # ======================================================
            with gr.Tab("Eliminar Libro"):
                codigo_eliminar = gr.Textbox(label="Código")
                boton_eliminar = gr.Button("Eliminar")
                salida_eliminar = gr.Textbox(label="Resultado")

                # Botón de confirmación oculto inicialmente
                boton_confirmar = gr.Button("Confirmar eliminación", visible=False)

                # Paso 1: preguntar confirmación
                def preguntar_confirmacion(codigo):
                    if not codigo.strip():
                        return "❌ Debe ingresar un código", gr.update(visible=False)
                    return f"⚠️ ¿Está seguro que quiere eliminar el libro con código {codigo}?", gr.update(visible=True)

                # Paso 2: ejecutar eliminación
                def ejecutar_eliminacion(codigo):
                    return eliminar_libro(codigo, "Sí"), gr.update(visible=False)

                # Evento: al pulsar "Eliminar" se muestra la pregunta y el botón de confirmar
                boton_eliminar.click(
                    fn=preguntar_confirmacion,
                    inputs=codigo_eliminar,
                    outputs=[salida_eliminar, boton_confirmar]
                )

                # Evento: al pulsar "Confirmar eliminación" se ejecuta la eliminación
                boton_confirmar.click(
                    fn=ejecutar_eliminacion,
                    inputs=codigo_eliminar,
                    outputs=[salida_eliminar, boton_confirmar]
                )

    # ======================================================
    # ESTADISTICAS
    # ======================================================
            with gr.Tab("Estadísticas"):
                boton_estadistica = gr.Button("Mostrar estadísticas")
                salida_resumen = gr.Textbox(label="Resumen", lines=6)
                salida_tabla = gr.Dataframe(
                    headers=["Título", "Cantidad", "Prestados", "Devueltos", "Disponibles"],
                    label="Detalle de libros",
                    interactive=False
                )
                boton_estadistica.click(fn=estadisticas, outputs=[salida_resumen, salida_tabla])

    # ======================================================
    # PRESTAMO
    # ======================================================
            with gr.Tab("Préstamo"):
                codigo_prestamo = gr.Textbox(label="Código del libro")
                cantidad_prestamo = gr.Number(label="Cantidad", precision=0)
                boton_prestamo = gr.Button("Realizar préstamo")
                salida_prestamo = gr.Textbox(label="Resultado")

                boton_prestamo.click(
                    fn=prestar_libros,
                    inputs=[codigo_prestamo, cantidad_prestamo],
                    outputs=salida_prestamo
                )

    # ======================================================
    # DEVOLVER LIBRO
    # ======================================================
            with gr.Tab("Devolver Libro"):
                codigo_devolver = gr.Textbox(label="Código")
                cantidad_devolver = gr.Number(label="Cantidad a devolver", value=1)
                boton_devolver = gr.Button("Devolver")
                salida_devolver = gr.Textbox(label="Resultado")

                boton_devolver.click(
                    fn=devolver_libros,
                    inputs=[codigo_devolver, cantidad_devolver],
                    outputs=salida_devolver
                )

    # ======================================================
    # CAMBIAR CONTRASEÑA
    # ======================================================
            with gr.Tab("Cambiar Contraseña"):
                usuario_cambio = gr.Textbox(label="Usuario")
                actual = gr.Textbox(label="Contraseña actual", type="password")
                nueva = gr.Textbox(label="Nueva contraseña", type="password")
                boton_cambiar = gr.Button("Actualizar")
                salida_cambiar = gr.Textbox(label="Resultado")

                boton_cambiar.click(
                    fn=cambiar_password,
                    inputs=[usuario_cambio, actual, nueva],
                    outputs=salida_cambiar
)

    # ======================================================
    # SALIR
    # ======================================================
            with gr.Tab("🚪 Salir del sistema"):
                salida_salir = gr.Textbox(label="Mensaje")
                boton_salir = gr.Button("Salir")
                boton_salir.click(
                    fn=salir,
                    inputs=None,
                    outputs=[salida_salir, login_panel, sistema_panel]
                )

    # ======================================================
    # EVENTOS
    # ======================================================
    boton_conectar.click(
        fn=conectar_bd,
        inputs=[usuario_bd, password_bd],
        outputs=[
            salida_conexion,
            conexion_panel,
            login_panel,
            usuario_bd,
            password_bd
        ]
    )

    boton_login_sesion.click(
        fn=login_sistema,
        inputs=[usuario_login, password_login],
        outputs=[
            salida_login_sesion,
            login_panel,
            sistema_panel,
            usuario_login,
            password_login
        ]
    )

    boton_registrar_login.click(
        fn=registrar_usuario_ui,
        inputs=[usuario_nuevo, password_nuevo],
        outputs=[
            salida_registro_login,
            usuario_nuevo,
            password_nuevo
        ]
    )

# ======================================================
# RUN
# ======================================================
if __name__ == "__main__":
    app.launch(inbrowser=True)

    # Al cerrar la app
    conexionBD.cerrar_conexion()

