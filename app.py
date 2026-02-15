import json
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from tools import HERRAMIENTAS, FUNCIONES_DISPONIBLES

# Cargar variables de entorno (.env)
load_dotenv()

# Inicializar el cliente de OpenAI
client = OpenAI()

# ── Configuración del asistente ──
MODELO = "gpt-4.1-nano"
INSTRUCCIONES = """
Eres un asistente virtual amable y conciso.
Respondes siempre en español.
Si no sabes algo, dilo con honestidad.
"""


# ── Procesamiento de respuestas con herramientas ──
def procesar_respuesta(mensajes):
    """
    Envía los mensajes a la API y procesa tool_calls si los hay.
    Retorna el texto final de la respuesta.
    """
    response = client.responses.create(
        model=MODELO,
        instructions=INSTRUCCIONES,
        input=mensajes,
        tools=HERRAMIENTAS,
        tool_choice="auto"
    )

    # Verificar si el modelo quiere usar alguna herramienta
    tool_calls = [item for item in response.output if item.type == "function_call"]

    # Si no hay tool calls, devolver la respuesta de texto directamente
    if not tool_calls:
        return response.output_text

    # Si hay tool calls, procesarlos
    nuevo_input = list(mensajes)
    nuevo_input += response.output

    for tool_call in tool_calls:
        nombre_funcion = tool_call.name
        argumentos = json.loads(tool_call.arguments)

        if nombre_funcion in FUNCIONES_DISPONIBLES:
            resultado = FUNCIONES_DISPONIBLES[nombre_funcion](**argumentos)
        else:
            resultado = json.dumps({"error": f"Función '{nombre_funcion}' no encontrada"})

        nuevo_input.append({
            "type": "function_call_output",
            "call_id": tool_call.call_id,
            "output": resultado
        })

    # Enviar de vuelta al modelo para que genere la respuesta final
    response_final = client.responses.create(
        model=MODELO,
        instructions=INSTRUCCIONES,
        input=nuevo_input,
        tools=HERRAMIENTAS
    )

    return response_final.output_text


# ── Interfaz ──
st.set_page_config(page_title="Mi Chatbot", page_icon="🤖")
st.title("🤖 Mi Chatbot con OpenAI")

# ── Sidebar ──
with st.sidebar:
    st.header("Configuración")
    st.write(f"**Modelo:** `{MODELO}`")
    st.write("**Herramientas disponibles:**")
    for tool in HERRAMIENTAS:
        st.write(f"- `{tool['name']}`")

    st.divider()

    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state.mensajes = []
        st.rerun()

# Inicializar el historial
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

# ── Mensaje de bienvenida ──
if not st.session_state.mensajes:
    with st.chat_message("assistant"):
        st.write("¡Hola! Soy tu asistente. Puedo ayudarte con consultas generales, "
                 "decirte la fecha y hora actual, o calcular precios con IVA. "
                 "¿En qué puedo ayudarte?")

# ── Mostrar historial ──
for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# ── Entrada del usuario ──
if prompt := st.chat_input("Escribe tu mensaje..."):

    with st.chat_message("user"):
        st.write(prompt)

    st.session_state.mensajes.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            respuesta = procesar_respuesta(st.session_state.mensajes)
        st.write(respuesta)

    st.session_state.mensajes.append({
        "role": "assistant",
        "content": respuesta
    })
