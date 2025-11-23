# app.py — Editor con autosave, consola bonita y exportar .py
import streamlit as st
import gramatica
import io
import sys
import re
import datetime

st.set_page_config(page_title="Compilador IDE", layout="wide")

# Intento usar streamlit-ace para mostrar números de línea en el editor (opcional)
USE_ACE = False
try:
    from streamlit_ace import st_ace
    USE_ACE = True
except Exception:
    USE_ACE = False

# Estilos: consola bonita y editor
st.markdown("""
<style>
/* Editor textarea oscuro (fallback) */
.stTextArea textarea {
    background-color: #1E1E1E;
    color: #00FF00;
    font-family: 'Courier New', monospace;
}

/* Consola bonita */
.console-box {
    background: #0b0b0b;
    color: #d4f8c4;
    font-family: 'Courier New', monospace;
    padding: 12px;
    border-radius: 6px;
    white-space: pre-wrap;
    overflow: auto;
    max-height: 380px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.6);
    border: 1px solid #222;
    font-size: 13px;
}

/* Botones pequeños junto a la consola */
.console-controls {
    display: flex;
    gap: 8px;
    align-items: center;
}
.small { font-size: 12px; color: #999; }
</style>
""", unsafe_allow_html=True)

# ---------------- estado persistente ----------------
if 'codigo_guardado' not in st.session_state:
    st.session_state['codigo_guardado'] = (
        "INICIO\n"
        "    numero = 5\n"
        "    SI numero > 0 ENTONCES\n"
        "        ESCRIBIR numero\n"
        "    FIN_SI\n"
        "FIN"
    )

# input_codigo guarda lo que contiene el editor entre reruns (autosave)
if 'input_codigo' not in st.session_state:
    st.session_state['input_codigo'] = st.session_state['codigo_guardado']

# consola log persistente (historial)
if 'consola_log' not in st.session_state:
    st.session_state['consola_log'] = ""

# utilidad para actualizar el autosave: on_change del text_area
def actualizar_codigo():
    # Streamlit ya actualizó st.session_state['input_codigo']
    st.session_state['codigo_guardado'] = st.session_state.get('input_codigo', '')

# muestra el error con número de línea (si aplica)
def mostrar_error_con_lineas(codigo, linea_error):
    lineas = codigo.split('\n')
    texto_enumerado = ""
    for i, linea in enumerate(lineas):
        num = i + 1
        marcador = ">> " if num == linea_error else "   "
        texto_enumerado += f"{marcador}{num:02d} | {linea}\n"
    return texto_enumerado

# ---------------- barra lateral ----------------
st.sidebar.title("Navegación")
opcion = st.sidebar.radio("Ir a:", ["💻 Compilador", "📖 Manual de Usuario"])
st.sidebar.markdown("---")
if not USE_ACE:
    st.sidebar.info("Para ver números de línea dentro del editor instala: `pip install streamlit-ace`.")

# ---------------- vista: compilador ----------------
if opcion == "💻 Compilador":
    st.title("Compilador de Diagramas a Python")

    # Editor (solo una columna — eliminé el panel derecho con números)
    st.subheader("Editor")
    if USE_ACE:
        entrada = st_ace(
            value=st.session_state['input_codigo'],
            language="text",
            theme="monokai",
            key="ace_editor",
            height=400,
            show_gutter=True,  # muestra números de línea
            show_print_margin=False,
            tab_size=4,
            wrap=True,
        )
        # sincronizar el contenido de ACE a session_state
        if entrada is not None:
            st.session_state['input_codigo'] = entrada
            # guardado automático
            st.session_state['codigo_guardado'] = entrada
    else:
        entrada = st.text_area(
            "Editor de Código",
            value=st.session_state['input_codigo'],
            height=400,
            key="input_codigo",
            on_change=actualizar_codigo
        )
        # st.text_area actualiza st.session_state['input_codigo'] automáticamente,
        # y actualizar_codigo() copia input_codigo -> codigo_guardado

    st.caption("El editor se guarda automáticamente. No hay panel derecho; la consola bonita aparece más abajo.")

    st.divider()

    # Botones de acción
    col1, col2, col3 = st.columns([1,1,1])
    with col1:
        compilar = st.button("🚀 Compilar y Mostrar Python")
    with col2:
        ejecutar = st.button("▶️ Ejecutar código generado")
    with col3:
        ejecutar_directo = st.button("▶️ Ejecutar sin compilar (ejecuta exactamente lo escrito)")

    # Consola y resultado
    st.subheader("Consola")
    # controles de consola: limpiar y descargar
    cols = st.columns([1,1,1])
    with cols[0]:
        if st.button("🧹 Limpiar consola"):
            st.session_state['consola_log'] = ""
    with cols[1]:
        if st.button("⬇️ Descargar consola"):
            # generar archivo con el log
            nombre_c = f"consola_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            st.download_button(label="Descargar log", data=st.session_state['consola_log'], file_name=nombre_c, mime="text/plain")
    with cols[2]:
        st.markdown("<div class='small'>Historial persistente entre ejecuciones</div>", unsafe_allow_html=True)

    # espacio para la consola bonita
    consola_placeholder = st.empty()

    # función para append al log y refrescar la consola bonita
    def append_to_console(text):
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        nueva = f"[{ts}] {text}\n"
        st.session_state['consola_log'] += nueva
        # render
        consola_placeholder.markdown(f"<div class='console-box'>{st.session_state['consola_log']}</div>", unsafe_allow_html=True)

    # mostrar consola inicial
    consola_placeholder.markdown(f"<div class='console-box'>{st.session_state['consola_log']}</div>", unsafe_allow_html=True)

    # --- ACCIÓN: Compilar ---
    if compilar:
        codigo_fuente_actual = st.session_state.get('input_codigo', st.session_state['codigo_guardado'])
        try:
            codigo_python = gramatica.compilar_codigo(codigo_fuente_actual)
            if codigo_python:
                # mostrar codigo generado
                st.success("✅ Compilación exitosa")
                st.markdown("**Código Python generado:**")
                st.code(codigo_python, language='python')

                # botón descargar .py
                nombre_archivo = f"codigo_generado_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
                st.download_button(
                    label="⬇️ Descargar código (.py)",
                    data=codigo_python,
                    file_name=nombre_archivo,
                    mime="text/x-python"
                )

                append_to_console("Compilación: OK. Código generado mostrado y disponible para descargar.")

            else:
                st.warning("La compilación no produjo instrucciones.")
                append_to_console("Compilación: no produjo instrucciones.")

        except SyntaxError as e:
            mensaje = str(e)
            st.error(f"❌ {mensaje}")
            # extraer línea si está en el mensaje
            match = re.search(r'línea (\d+)', mensaje)
            if match:
                linea_num = int(match.group(1))
                bloque_error = mostrar_error_con_lineas(codigo_fuente_actual, linea_num)
                st.code(bloque_error, language='text')
                append_to_console(f"Error de sintaxis en línea {linea_num}: {e}")
            else:
                append_to_console(f"Error de sintaxis: {e}")

        except Exception as e:
            st.error(f"Error inesperado: {e}")
            append_to_console(f"Error inesperado durante compilación: {e}")

    # --- ACCIÓN: Ejecutar (compilar + ejecutar generado) ---
    if ejecutar:
        codigo_fuente_actual = st.session_state.get('input_codigo', st.session_state['codigo_guardado'])
        try:
            codigo_python = gramatica.compilar_codigo(codigo_fuente_actual)
            if not codigo_python:
                st.warning("No hay código generado para ejecutar.")
                append_to_console("Ejecución: no hay código generado.")
            else:
                st.success("Ejecutando código generado...")
                # capturar stdout
                stdout_capture = io.StringIO()
                try:
                    # sandbox restringido (puedes ampliar si quieres)
                    safe_builtins = {
                        'print': print,
                        'range': range,
                        'len': len,
                        'int': int,
                        'str': str,
                        'float': float,
                        'bool': bool,
                        'list': list,
                        'dict': dict,
                        'set': set,
                        'tuple': tuple,
                        'enumerate': enumerate,
                        'abs': abs,
                    }
                    exec_globals = {'__builtins__': safe_builtins}
                    exec_locals = {}

                    old_stdout = sys.stdout
                    sys.stdout = stdout_capture
                    try:
                        exec(codigo_python, exec_globals, exec_locals)
                    finally:
                        sys.stdout = old_stdout

                    output_text = stdout_capture.getvalue()
                    # mostrar en consola bonita y en bloque extra
                    if output_text.strip() == "":
                        append_to_console("Ejecución finalizada: (sin salida)")
                        st.info("La ejecución terminó sin imprimir nada.")
                    else:
                        append_to_console("Salida del programa:\n" + output_text.strip())
                        # también mostramos un bloque con la salida inmediata
                        st.markdown("**Salida (inmediata):**")
                        st.code(output_text, language='text')

                except Exception as e_exec:
                    st.error(f"Error durante la ejecución: {e_exec}")
                    append_to_console(f"Error en ejecución: {e_exec}")

        except SyntaxError as e:
            st.error(f"❌ {e}")
            append_to_console(f"Error de compilación antes de ejecutar: {e}")
        except Exception as e:
            st.error(f"Error inesperado: {e}")
            append_to_console(f"Error inesperado: {e}")

    # --- ACCIÓN: Ejecutar directo (sin pasar por gramática) ---
    if ejecutar_directo:
        codigo_directo = st.session_state.get('input_codigo', st.session_state['codigo_guardado'])
        st.info("Ejecutando directamente el contenido del editor (sin compilar).")
        stdout_capture = io.StringIO()
        try:
            safe_builtins = {
                'print': print,
                'range': range,
                'len': len,
                'int': int,
                'str': str,
                'float': float,
                'bool': bool,
                'list': list,
                'dict': dict,
                'set': set,
                'tuple': tuple,
                'enumerate': enumerate,
                'abs': abs,
            }
            exec_globals = {'__builtins__': safe_builtins}
            exec_locals = {}

            old_stdout = sys.stdout
            sys.stdout = stdout_capture
            try:
                exec(codigo_directo, exec_globals, exec_locals)
            finally:
                sys.stdout = old_stdout

            output_text = stdout_capture.getvalue()
            if output_text.strip() == "":
                append_to_console("Ejecución directa: finalizada (sin salida)")
                st.info("La ejecución terminó sin imprimir nada.")
            else:
                append_to_console("Ejecución directa - salida:\n" + output_text.strip())
                st.markdown("**Salida directa (inmediata):**")
                st.code(output_text, language='text')

        except Exception as e:
            st.error(f"Error durante la ejecución directa: {e}")
            append_to_console(f"Error en ejecución directa: {e}")

# ---------------- vista: documentación ----------------
elif opcion == "📖 Manual de Usuario":
    st.title("Documentación del Lenguaje")
    st.info("El editor se guarda automáticamente al escribir; la consola guarda un historial persistente entre ejecuciones.")
    caracteres = len(st.session_state['codigo_guardado'])
    st.success(f"💾 Memoria activa: Tu código guardado tiene {caracteres} caracteres.")
    st.divider()
    st.header("1. Estructura Básica")
    st.write("Todo programa debe iniciar con `INICIO` y terminar con `FIN`.")
    st.code("INICIO\n   ...\nFIN", language="text")
    st.header("2. Variables y Asignación")
    st.write("Para guardar un valor, usa el signo `=`.")
    st.code("x = 10\nnombre = \"Juan\"", language="python")
    st.header("3. Imprimir en pantalla")
    st.write("Usa la palabra `ESCRIBIR` seguida de lo que quieras mostrar.")
    st.code("ESCRIBIR \"Hola Mundo\"\nESCRIBIR x", language="python")
    st.header("4. Decisiones (SI / SINO)")
    st.write("Evalúa una condición. Recuerda cerrar con `FIN_SI`.")
    st.code("""
SI edad > 18 ENTONCES
    ESCRIBIR "Es mayor de edad"
SINO
    ESCRIBIR "Es menor"
FIN_SI
    """, language="python")
    st.header("5. Ciclos (MIENTRAS)")
    st.write("Repite instrucciones mientras la condición sea verdadera.")
    st.code("""
contador = 0
MIENTRAS contador < 10 HACER
    ESCRIBIR contador
    contador = contador + 1
FIN_MIENTRAS
    """, language="python")
