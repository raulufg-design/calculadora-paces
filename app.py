import streamlit as st
import pandas as pd

st.set_page_config(page_title="Evolution Run - Paces e Planilhas", page_icon="🏃", layout="centered")

# CSS Minimalista e Focado em Conversão
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stAppViewContainer"] {
        background-color: #0d0d0d;
        color: #ffffff;
    }
    .titulo {
        text-align: center;
        color: #00AEEF;
        font-family: 'Montserrat', sans-serif;
        font-weight: 900;
        margin-bottom: 5px;
    }
    .subtitulo {
        text-align: center;
        color: #888;
        font-family: 'Montserrat', sans-serif;
        font-size: 0.9rem;
        margin-bottom: 20px;
        letter-spacing: 1px;
    }
    .stButton > button {
        background-color: #00AEEF;
        color: white;
        font-weight: 700;
        border: none;
        height: 60px;
        border-radius: 8px;
        font-size: 16px;
        letter-spacing: 1px;
        transition: 0.3s;
        margin-top: 15px;
    }
    .stButton > button:hover {
        background-color: #008CBE;
    }
    .link-comprar {
        font-size: 0.85rem;
        color: #00AEEF;
        text-decoration: none;
        display: block;
        margin-top: -5px;
        margin-bottom: 25px;
        font-weight: bold;
    }
    .disclaimer-planilha {
        background-color: rgba(255, 170, 0, 0.1);
        border-left: 4px solid #FFAA00;
        padding: 15px;
        border-radius: 5px;
        margin-top: 20px;
        font-size: 0.85rem;
        color: #ffd480;
        line-height: 1.4;
    }
    /* Estilização da Tabela */
    [data-testid="stDataFrame"] {
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 class='titulo'>EVOLUTION RUN</h2>", unsafe_allow_html=True)
st.markdown("<div class='subtitulo'>CALCULADORA & PLANILHAS ESTÁTICAS</div>", unsafe_allow_html=True)

# Lote de Códigos para Venda
codigos_validos = ["EVOLUTION", "RAUL2026", "EVO001", "EVO002", "EVO003", "VIP001"]

# Motor Matemático
def converter_para_minutos(tempo_str):
    t = str(tempo_str).replace('.', ':').replace(',', ':').strip()
    if ':' in t:
        partes = t.split(':')
        if len(partes) == 1: return float(partes[0])
        elif len(partes) == 2: return int(partes[0]) + int(partes[1])/60
        elif len(partes) == 3: return int(partes[0])*60 + int(partes[1]) + int(partes[2])/60
    numeros = "".join(filter(str.isdigit, t))
    if len(numeros) <= 2: return float(numeros)
    elif len(numeros) == 3: return int(numeros[0]) + int(numeros[1:])/60
    elif len(numeros) == 4: return int(numeros[:2]) + int(numeros[2:])/60
    elif len(numeros) == 5: return int(numeros[0])*60 + int(numeros[1:3]) + int(numeros[3:])/60
    elif len(numeros) == 6: return int(numeros[:2])*60 + int(numeros[2:4]) + int(numeros[4:])/60
    raise ValueError

def formatar_pace(segundos_totais):
    s_int = int(round(segundos_totais))
    m =
