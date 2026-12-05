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
    m = s_int // 60
    s = s_int % 60
    return f"{m:02d}:{s:02d}"

# --- SEÇÃO 1: DADOS ATUAIS (GRATUITO) ---
distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097, "42 km": 42.195}
dist_nome = st.selectbox("1. Qual foi a distância do seu último teste ou prova?", list(distancias.keys()))

st.markdown("<p style='font-size:0.8rem; color:#aaa; margin-bottom:-10px;'>Digite o tempo direto (Ex: 5000 para 50 min)</p>", unsafe_allow_html=True)
tempo_atual = st.text_input("Tempo Realizado (Atual)", placeholder="Ex: 5000")

# --- SEÇÃO 2: COMPRA DE PLANILHA PARA OBJETIVO ESPECÍFICO (VIP) ---
st.markdown("---")
st.markdown("### 🚀 Planilha para Objetivo Específico (VIP)")
st.write("Preencha os dados abaixo e insira seu código para gerar sua distribuição de treinos para bater o Recorde Pessoal.")

col1, col2 = st.columns(2)
with col1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado", placeholder="Ex: 4500 (Opcional)")
    dias_treino = st.selectbox("Dias de treino por semana", [3, 4, 5, 6])
with col2:
    senha_vip = st.text_input("Código VIP", type="password", placeholder="Insira o código")
    volume_sem = st.number_input("Volume Semanal (km)", min_value=15, max_value=120, value=30, step=5)

wpp_venda = "https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Como%20faço%20para%20comprar%20um%20Código%20VIP%20e%20liberar%20minha%20planilha%20de%20treinos%20específica?"
st.markdown(f"<a href='{wpp_venda}' target='_blank' class='link-comprar'>Não tem um código? Clique aqui para comprar a Planilha.</a>", unsafe_allow_html=True)

# --- PROCESSAMENTO GERAL ---
if st.button("PROCESSAR MEUS DADOS", type="primary", use_container_width=True):
    if tempo_atual:
        try:
            minutos_atual = converter_para_minutos(tempo_atual)
            pace_atual_sec = (minutos_atual / distancias[dist_nome]) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[distancias[dist_nome]]
            ref_sec = pace_atual_sec * fator
            
            st.success("Dados lidos com sucesso!")
            
            # RESULTADOS GERAIS (Sempre exibe)
            st.subheader("🛡️ Suas Zonas Atuais (Base Aeróbica)")
            c1, c2, c3 = st.columns(3)
            c1.metric("Z1 (Regenerativo)", f"{formatar_pace(ref_sec + 75)} a {formatar_pace(ref_sec + 105)}")
            c2.metric("Z2 (Endurance)", f"{formatar_pace(ref_sec + 45)} a {formatar_pace(ref_sec + 75)}")
            c3.metric("Z3 (Tempo Run)", f"{formatar_pace(ref_sec + 25)} a {formatar_pace(ref_sec + 45)}")
            
            # LÓGICA DA PLANILHA (Exige Código)
            if tempo_alvo:
                if senha_vip.upper() in codigos_validos:
                    minutos_alvo = converter_para_minutos(tempo_alvo)
                    pace_alvo_sec = (minutos_alvo / distancias[dist_nome]) * 60
                    ref_alvo_sec = pace_alvo_sec * fator
                    
                    st.divider()
                    st.subheader(f"🎯 Paces Específicos para o Alvo")
                    
                    v1, v2, v3 = st.columns(3)
                    v1.metric("Pace Alvo (Prova)", formatar_pace(pace_alvo_sec))
                    v2.metric("Z4 Alvo (Limiar)", f"{formatar_pace(ref_alvo_sec + 5)} a {formatar_pace(ref_alvo_sec + 20)}")
                    v3.metric("Z5 Alvo (VO2)", f"{formatar_pace(ref_alvo_sec - 10)} a {formatar_pace(ref_alvo_sec + 5)}")
                    
                    st.divider()
                    st.markdown(f"### 🗓️ Planilha Estática ({volume_sem}km em {dias_treino} dias)")
                    
                    vol_longo = round(volume_sem * 0.35)
                    vol_tiros = round(volume_sem * 0.15)
                    vol_limiar = round(volume_sem * 0.20)
                    vol_leve = volume_sem - (vol_longo + vol_tiros + vol_limiar)
                    
                    planilha = []
                    if dias_treino == 3:
                        planilha = [
                            {"Treino": "Tiros (Z5)", "Metragem": f"{vol_tiros} km", "Instruções": f"Tiros no Pace Alvo + Aquecimento Z1"},
                            {"Treino": "Tempo Run (Z3/Z4)", "Metragem": f"{vol_limiar + round(vol_leve*0.5)} km", "Instruções": "Rodagem firme no pace de limiar"},
                            {"Treino": "Longo (Z2)", "Metragem": f"{vol_longo + round(vol_leve*0.5)} km", "Instruções": "Rodagem constante. Foco no volume."}
                        ]
                    elif dias_treino == 4:
                        planilha = [
                            {"Treino": "Tiros (Z5)", "Metragem": f"{vol_tiros} km", "Instruções": f"Aquecimento + Tiros de 400m a 1000m"},
                            {"Treino": "Limiar (Z4)", "Metragem": f"{vol_limiar} km", "Instruções": "Treino contínuo desconfortável"},
                            {"Treino": "Rodagem (Z1)", "Metragem": f"{round(vol_leve)} km", "Instruções": "Corrida bem leve de recuperação"},
                            {"Treino": "Longo (Z2)", "Metragem": f"{vol_longo} km", "Instruções": "Ritmo de endurance puro (Z2)"}
                        ]
                    elif dias_treino >= 5:
                        planilha = [
                            {"Treino": "Rodagem (Z1)", "Metragem": f"{round(vol_leve * 0.4)} km", "Instruções": "Soltura regenerativa"},
                            {"Treino": "Tiros (Z5)", "Metragem": f"{vol_tiros} km", "Instruções": "Sessão principal de velocidade (Pista)"},
                            {"Treino": "Limiar (Z4)", "Metragem": f"{vol_limiar} km", "Instruções": "Sustentação de pace"},
                            {"Treino": "Rodagem (Z2)", "Metragem": f"{round(vol_leve * 0.6)} km", "Instruções": "Construção aeróbica moderada"},
                            {"Treino": "Longo (Z2)", "Metragem": f"{round(volume_sem * 0.30)} km", "Instruções": "Treino chave da semana"}
                        ]
                        if dias_treino == 6:
                            planilha.insert(3, {"Treino": "Regenerativo", "Metragem": "5 km", "Instruções": "Limpeza de lactato (Z1)"})

                    df_treinos = pd.DataFrame(planilha)
                    st.dataframe(df_treinos, hide_index=True)
                    
                    # AVISO DE RESPONSABILIDADE (DISCLAIMER)
                    st.markdown("""
                    <div class="disclaimer-planilha">
                        <strong>⚠️ ATENÇÃO:</strong> Esta é uma planilha <strong>estática</strong> gerada matematicamente para um objetivo específico com base no seu volume atual.<br><br>
                        <strong>Ela NÃO substitui o acompanhamento aprofundado de uma assessoria esportiva.</strong> A evolução real e segura na corrida exige ajustes semanais de carga, leitura de fadiga, análise de altimetria e correções que apenas o olho e o feedback do treinador podem proporcionar.
                    </div>
                    """, unsafe_allow_html=True)
                    
                else:
                    st.error("🔒 Código VIP incorreto ou já utilizado. Verifique a digitação ou adquira um novo código.")
            
            st.divider()
            st.markdown(f"[💬 Conheça a Assessoria Completa Evolution Run](https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Gostaria%20de%20entender%20como%20funciona%20o%20acompanhamento%20individualizado%20no%20Sisrun.)")
            
        except ValueError:
            st.error("Erro na leitura dos números. Digite como 5000 (50min) ou 25612 (2h56).")
