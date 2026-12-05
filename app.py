import streamlit as st

st.set_page_config(page_title="Paces - Raul Romão", page_icon="🏃", layout="centered")

# CSS Focado no Celular (Mobile-First) e Estética Premium
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;700;900&display=swap');

    * {font-family: 'Montserrat', sans-serif !important;}
    
    [data-testid="stAppViewContainer"] {
        background-color: #0a0a0a;
        color: #ffffff;
    }

    /* Ajustes para Celular: Espaçamentos menores e fontes ajustadas */
    .mobile-title {
        text-align: center; 
        color: #e0e0e0; 
        font-weight: 300; 
        font-size: 1.1rem;
        margin-bottom: 25px;
    }

    /* Botão Principal */
    .stButton > button {
        background: linear-gradient(135deg, #00AEEF 0%, #006b8f 100%);
        color: white;
        font-weight: 700;
        border: none;
        width: 100%;
        height: 60px;
        border-radius: 12px;
        font-size: 18px;
        text-transform: uppercase;
        margin-top: 5px;
    }

    /* Cards de Zona - Empilhados e Bonitos para Celular */
    .zona-card {
        background: #141414;
        border-left: 5px solid #00AEEF;
        padding: 18px 15px;
        border-radius: 8px;
        margin-bottom: 12px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.5);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .zona-info {
        display: flex;
        flex-direction: column;
        width: 60%;
    }
    .zona-titulo {
        color: #00AEEF;
        font-weight: 700;
        font-size: 1rem;
        text-transform: uppercase;
    }
    .zona-desc {
        color: #888888;
        font-size: 0.75rem;
        margin-top: 3px;
        line-height: 1.2;
    }
    .zona-pace {
        font-size: 1.4rem;
        font-weight: 900;
        color: #ffffff;
        text-align: right;
        width: 40%;
    }

    /* Botão do WhatsApp (Integração com sua Assessoria) */
    .cta-whatsapp {
        background-color: #25D366;
        color: white;
        text-align: center;
        padding: 15px;
        border-radius: 8px;
        font-weight: 700;
        text-decoration: none;
        display: block;
        margin-top: 15px;
        font-size: 1.1rem;
    }
    .cta-whatsapp:hover {
        background-color: #1ebe57;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# Cabeçalho
st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
st.markdown("<div class='mobile-title'>Calculadora Inteligente de Paces</div>", unsafe_allow_html=True)

# Entradas (Inputs ficam um embaixo do outro no celular automaticamente)
distancia_teste = st.selectbox("Qual foi a distância do seu teste ou prova?", ["3 km", "5 km", "10 km", "21 km"])
tempo_teste = st.text_input("Tempo Realizado (MM:SS ou HH:MM:SS)", placeholder="Ex: 22:30 ou 01:45:00")

if st.button("DESCOBRIR MEUS PACES"):
    if tempo_teste:
        try:
            partes = tempo_teste.split(':')
            if len(partes) == 2:
                minutos, segundos = map(int, partes)
                tempo_total_min = minutos + (segundos / 60)
            elif len(partes) == 3:
                horas, minutos, segundos = map(int, partes)
                tempo_total_min = (horas * 60) + minutos + (segundos / 60)
            else:
                raise ValueError

            dist_map = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097}
            dist_km = dist_map[distancia_teste]
            pace_teste_min_km = tempo_total_min / dist_km
            
            fator_ajuste = 1.06 if dist_km == 3 else (1.0 if dist_km == 5 else (0.93 if dist_km == 10 else 0.88))
            pace_ref = pace_teste_min_km * fator_ajuste
            
            def format_pace(min_dec):
                m = int(min_dec)
                s = int((min_dec - m) * 60)
                return f"{m:02d}:{s:02d}"

            zonas = [
                {"nome": "Z1 - Regenerativo", "min": pace_ref + 1.20, "max": pace_ref + 1.50, "desc": "Recuperação. Ajuda a limpar o corpo pós-treino forte."},
                {"nome": "Z2 - Endurance", "min": pace_ref + 0.70, "max": pace_ref + 1.10, "desc": "Aqui você constrói sua base aeróbica e queima gordura."},
                {"nome": "Z3 - Tempo Run", "min": pace_ref + 0.30, "max": pace_ref + 0.50, "desc": "Ritmo alvo para sustentar em provas mais longas."},
                {"nome": "Z4 - Limiar", "min": pace_ref + 0.05, "max": pace_ref + 0.15, "desc": "Treina o corpo a suportar o ácido lático. Desconfortável."},
                {"nome": "Z5 - VO2 Máx", "min": pace_ref - 0.15, "max": pace_ref + 0.00, "desc": "Tiros longos para aumentar sua capacidade respiratória."},
                {"nome": "Z6 - Velocidade", "min": pace_ref - 0.35, "max": pace_ref - 0.20, "desc": "Tiros curtos focados na mecânica e economia de corrida."}
            ]
            
            st.markdown("<br>### 🎯 Suas Zonas de Treino", unsafe_allow_html=True)
            
            for z in zonas:
                st.markdown(f"""
                <div class="zona-card">
                    <div class="zona-info">
                        <span class="zona-titulo">{z['nome']}</span>
                        <span class="zona-desc">{z['desc
