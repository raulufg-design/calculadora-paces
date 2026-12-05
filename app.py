import streamlit as st

st.set_page_config(page_title="Evolution Run - Paces", page_icon="🏃", layout="centered")

# CSS Minimalista para esconder menus nativos e deixar com cara de App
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
        margin-bottom: 30px;
        letter-spacing: 1px;
    }
    .stButton > button {
        background-color: #00AEEF;
        color: white;
        font-weight: 700;
        border: none;
        height: 55px;
        border-radius: 8px;
        font-size: 16px;
        letter-spacing: 1px;
        transition: 0.3s;
    }
    .stButton > button:hover {
        background-color: #008CBE;
    }
    </style>
""", unsafe_allow_html=True)

try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 class='titulo'>EVOLUTION RUN</h2>", unsafe_allow_html=True)
st.markdown("<div class='subtitulo'>CALCULADORA DE PERFORMANCE</div>", unsafe_allow_html=True)

# --- MOTOR MATEMÁTICO INTELIGENTE (SEM PRECISAR DE DOIS PONTOS) ---
def converter_para_minutos(tempo_str):
    # Tira espaços e troca ponto/vírgula por dois pontos (se o aluno ainda usar)
    t = str(tempo_str).replace('.', ':').replace(',', ':').strip()
    
    # Se o aluno usou dois pontos (ex: 50:00 ou 2:56:12)
    if ':' in t:
        partes = t.split(':')
        if len(partes) == 1: return float(partes[0])
        elif len(partes) == 2: return int(partes[0]) + int(partes[1])/60
        elif len(partes) == 3: return int(partes[0])*60 + int(partes[1]) + int(partes[2])/60
    
    # Se o aluno digitou apenas números (O MODO INTELIGENTE)
    numeros = "".join(filter(str.isdigit, t))
    
    if len(numeros) <= 2: 
        return float(numeros) # Ex: 50 -> 50:00
    elif len(numeros) == 3: 
        return int(numeros[0]) + int(numeros[1:])/60 # Ex: 530 -> 05:30
    elif len(numeros) == 4: 
        return int(numeros[:2]) + int(numeros[2:])/60 # Ex: 5000 -> 50:00
    elif len(numeros) == 5: 
        return int(numeros[0])*60 + int(numeros[1:3]) + int(numeros[3:])/60 # Ex: 25612 -> 02:56:12
    elif len(numeros) == 6: 
        return int(numeros[:2])*60 + int(numeros[2:4]) + int(numeros[4:])/60 # Ex: 025612 -> 02:56:12
    
    raise ValueError

def formatar_pace(segundos_totais):
    s_int = int(round(segundos_totais))
    m = s_int // 60
    s = s_int % 60
    return f"{m:02d}:{s:02d}"

# --- ENTRADA DE DADOS ---
distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097, "42 km": 42.195}
dist_nome = st.selectbox("Qual foi a distância do teste ou prova?", list(distancias.keys()))

st.markdown("<p style='font-size:0.85rem; color:#aaa; margin-bottom:-10px;'>Pode digitar direto! Ex: 5000 (para 50:00) ou 25612 (para 02:56:12)</p>", unsafe_allow_html=True)
tempo_atual = st.text_input("Tempo Realizado", placeholder="Ex: 5000")

# --- ÁREA VIP (PROJETO RP) ---
st.markdown("---")
st.markdown("### 🚀 Projeto Recorde Pessoal (Área VIP)")
st.write("Destrave seus treinos específicos de pista e limiar para o seu novo RP.")

col1, col2 = st.columns(2)
with col1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado", placeholder="Ex: 4500")
with col2:
    senha_vip = st.text_input("Código VIP", type="password", placeholder="Digite a senha")

# --- PROCESSAMENTO ---
if st.button("CALCULAR MEUS TREINOS", type="primary", use_container_width=True):
    if tempo_atual:
        try:
            minutos_atual = converter_para_minutos(tempo_atual)
            pace_atual_sec = (minutos_atual / distancias[dist_nome]) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[distancias[dist_nome]]
            ref_sec = pace_atual_sec * fator
            
            st.success("Ritmos processados com sucesso!")
            
            st.subheader("🛡️ Zonas de Base (Seu Fôlego Atual)")
            st.write("Use estes ritmos nas rodagens longas para construir mitocôndrias sem se lesionar.")
            
            c1, c2, c3 = st.columns(3)
            c1.metric("Z1 (Regenerativo)", f"{formatar_pace(ref_sec + 75)} a {formatar_pace(ref_sec + 105)}")
            c2.metric("Z2 (Endurance)", f"{formatar_pace(ref_sec + 45)} a {formatar_pace(ref_sec + 75)}")
            c3.metric("Z3 (Tempo Run)", f"{formatar_pace(ref_sec + 25)} a {formatar_pace(ref_sec + 45)}")
            
            # LÓGICA VIP
            if tempo_alvo:
                if senha_vip.upper() == "EVOLUTION":
                    minutos_alvo = converter_para_minutos(tempo_alvo)
                    pace_alvo_sec = (minutos_alvo / distancias[dist_nome]) * 60
                    ref_alvo_sec = pace_alvo_sec * fator
                    
                    st.divider()
                    st.subheader(f"🎯 Projeto {dist_nome} em {formatar_pace(minutos_alvo*60)}")
                    st.write("Paces rigorosos que você precisará buscar nos treinos de alta intensidade.")
                    
                    v1, v2 = st.columns(2)
                    v1.metric("Pace de Prova (Alvo)", formatar_pace(pace_alvo_sec))
                    v2.metric("Z4 (Limiar Alvo)", f"{formatar_pace(ref_alvo_sec + 5)} a {formatar_pace(ref_alvo_sec + 20)}")
                    
                    st.write("⏱️ **Tempos de passagem na Pista (Baseado no seu alvo):**")
                    t1, t2 = st.columns(2)
                    pace_tiro = ref_alvo_sec - 10 
                    t1.metric("Tiro de 400m", formatar_pace((pace_tiro / 1000) * 400))
                    t2.metric("Tiro de 1000m", formatar_pace(pace_tiro))
                    
                else:
                    st.error("🔒 Código VIP incorreto. Fale com o seu treinador da Evolution Run para liberar sua meta de Recorde Pessoal.")
            
            st.divider()
            st.write("⚠️ **Aviso:** A aplicação destes ritmos exige periodização de carga e descanso feita por um profissional.")
            st.markdown(f"[💬 Falar com a Evolution Run no WhatsApp](https://api.whatsapp.com/send?phone=5562981045600&text=Oi Raul! Usei a calculadora e quero ser aluno VIP para bater meu RP.)")
            
        except ValueError:
            st.error("Ops! Não consegui ler os números. Tente digitar como 5000 (para 50 min) ou 25612 (para 2h56).")
