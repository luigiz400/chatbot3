import streamlit as st
import json
import os
from groq import Groq
from dotenv import load_dotenv

# ==========================
# CONFIG GENERAL
# ==========================
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

with open("catalogo.json", "r", encoding="utf-8") as f:
    catalogo = json.load(f)

DIRECCION = "📍 Av. Tecnológico 123, Col. Centro, Culiacán, Sinaloa."
TELEFONO = "📞 667-123-4567"


# ==========================
# UTILIDADES
# ==========================
def normalizar(texto: str):
    return texto.lower().strip()


def detectar_producto(texto):
    texto = normalizar(texto)
    for p in catalogo:
        if p["nombre"].lower() in texto:
            return p
    return None


# ==========================
# IA SOLO COMO SOPORTE
# ==========================
def consulta_ia(contexto):
    """Manda toda la conversación para mantener memoria."""
    messages = [{"role": "system",
                 "content": "Eres un vendedor experto de videojuegos. Responde directo, amable y profesional."}]
    for rol, msg in contexto:
        messages.append({"role": "assistant" if rol == "bot" else "user", "content": msg})

    r = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        temperature=0.2
    )
    return r.choices[0].message.content


# ==========================
# UI STREAMLIT
# ==========================
st.set_page_config(page_title="Gamer Store Bot", page_icon="🎮")
st.title("🎮 Gamer Store — ChatBot IA")
st.write("Consulta precios, juegos o disponibilidad.")

# estados persistentes
if "chat" not in st.session_state:
    st.session_state.chat = []

if "ultimo_producto" not in st.session_state:
    st.session_state.ultimo_producto = None

msg = st.chat_input("Haz una pregunta...")

if msg:
    user = normalizar(msg)
    st.session_state.chat.append(("user", msg))

    # =====================================
    # 1 — RESPUESTA DIRECTA A COMPRA
    # =====================================
    if user in ["si", "sí", "dale", "claro", "comprar"]:
        producto = st.session_state.ultimo_producto
        if producto:
            respuesta = f"""
Excelente 😎
➡️ Para comprar **{producto}**, puedes visitarnos:

{DIRECCION}
{TELEFONO}

Te esperamos 🕹️🔥
"""
        else:
            respuesta = "¿Qué juego deseas comprar?"
        st.session_state.chat.append(("bot", respuesta))

    # =====================================
    # 2 — RESPUESTA A NEGATIVO
    # =====================================
    elif user in ["no", "nel", "no gracias", "no quiero"]:
        st.session_state.ultimo_producto = None
        st.session_state.chat.append(("bot", "👌 No hay problema. ¿Qué otro juego te interesa?"))

    # =====================================
    # 3 — DETECTAR PRODUCTO SIN IA
    # =====================================
    else:
        producto = detectar_producto(user)

        if producto:
            st.session_state.ultimo_producto = producto["nombre"]
            resp = (
                f"🎮 **{producto['nombre']}**\n"
                f"💵 Precio: **${producto['precio']} MXN**\n"
                f"🕹️ Plataforma: **{producto['plataforma']}**\n\n"
                f"👉 ¿Deseas comprarlo?"
            )
            st.session_state.chat.append(("bot", resp))

        # =====================================
        # 4 — NO DETECTA PRODUCTO → IA
        # =====================================
        else:
            resp = consulta_ia(st.session_state.chat)
            st.session_state.chat.append(("bot", resp))


# Render
for rol, msg in st.session_state.chat:
    st.chat_message("assistant" if rol == "bot" else "user").markdown(msg)
