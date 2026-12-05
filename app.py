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
        font-family: sans-serif;
        font-weight: 900;
        margin-bottom: 5px;
    }
    .subtitulo {
        text-align: center;
        color: #888;
        font-family: sans-serif;
        font-size: 0.9rem;
        margin-bottom: 30px;
    }
    </style>
""", unsafe_allow_html=True)

try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 class='titulo'>EVOLUTION RUN</h2>", unsafe_allow_html=True)
st.markdown("<div class='subtitulo'>CALCULADORA DE PERFORMANCE</div>", unsafe_allow_html=True)

# --- FUNÇÕES MATEMÁTICAS BLINDADAS ---
def converter_para_minutos(tempo_str):
    t = str(tempo_str).replace('.', ':').replace(',', ':').strip()
    partes = t.split(':')
    if len(partes) == 1: return float(partes[0])
    elif len(partes) == 2: return int(partes[0]) + int(partes[1])/60
    elif len(partes) == 3: return int(partes[0])*60 + int(partes[1]) + int(partes[2])/60
    else: raise ValueError

def formatar_pace(segundos_totais):
    s_int = int(round(segundos_totais))
    m = s_int // 60
    s = s_int % 60
    return f"{m:02d}:{s:02d}"

# --- ENTRADA DE DADOS ---
distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097, "42 km": 42.195}
dist_nome = st.selectbox("Distância", list(distancias.keys()))
dist_km = distancias[dist_nome]

tempo_atual = st.text_input("Seu Tempo Atual (MM:SS)", placeholder="Ex: 50:00")

# --- ÁREA DE MONETIZAÇÃO (VIP) ---
st.markdown("---")
st.markdown("### 🚀 Projeto Recorde Pessoal (Área VIP)")
st.write("Quer planejar os treinos para bater seu RP? Insira seu tempo alvo e o código de aluno da Evolution Run.")

col1, col2 = st.columns(2)
with col1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado", placeholder="Ex: 45:00")
with col2:
    senha_vip = st.text_input("Código de Acesso VIP", type="password", placeholder="Digite EVOLUTION")

# --- PROCESSAMENTO ---
if st.button("CALCULAR MEUS TREINOS", type="primary", use_container_width=True):
    if tempo_atual:
        try:
            # Cálculos do Tempo Atual (Base Aeróbica)
            minutos_atual = converter_para_minutos(tempo_atual)
            pace_atual_sec = (minutos_atual / dist_km) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[dist_km]
            ref_sec = pace_atual_sec * fator
            
            st.success("Cálculo realizado com sucesso!")
            
            st.subheader("🛡️ Zonas de Base (Fisiologia Atual)")
            st.write("Treine nestas zonas para construir sua base sem se machucar.")
            
            # Usando métricas nativas do Streamlit (Sem bugs no celular)
            c1, c2, c3 = st.columns(3)
            c1.metric("Z1 (Regenerativo)", f"{formatar_pace(ref_sec + 75)} a {formatar_pace(ref_sec + 105)}")
            c2.metric("Z2 (Endurance)", f"{formatar_pace(ref_sec + 45)} a {formatar_pace(ref_sec + 75)}")
            c3.metric("Z3 (Tempo Run)", f"{formatar_pace(ref_sec + 25)} a {formatar_pace(ref_sec + 45)}")
            
            # Lógica VIP
            if tempo_alvo:
                if senha_vip.upper() == "EVOLUTION":
                    # Cálculos do Tempo Alvo
                    minutos_alvo = converter_para_minutos(tempo_alvo)
                    pace_alvo_sec = (minutos_alvo / dist_km) * 60
                    ref_alvo_sec = pace_alvo_sec * fator
                    
                    st.divider()
                    st.subheader(f"🎯 Projeto {dist_nome} em {tempo_alvo}")
                    st.write("Para atingir seu alvo, estes são os ritmos específicos que você precisará buscar nos treinos de qualidade (pista e limiar).")
                    
                    v1, v2 = st.columns(2)
                    v1.metric("Pace de Prova (Alvo)", formatar_pace(pace_alvo_sec))
                    v2.metric("Z4 (Limiar Alvo)", f"{formatar_pace(ref_alvo_sec + 5)} a {formatar_pace(ref_alvo_sec + 20)}")
                    
                    st.write("⏱️ **Tempos exatos para os tiros (Baseado no seu alvo):**")
                    t1, t2 = st.columns(2)
                    pace_tiro = ref_alvo_sec - 10 # Pace base de VO2
                    t1.metric("Tiros de 400m", formatar_pace((pace_tiro / 1000) * 400))
                    t2.metric("Tiros de 1000m", formatar_pace(pace_tiro))
                    
                else:
                    st.error("🔒 Código VIP incorreto. Fale com seu treinador da Evolution Run para liberar o planejamento de Recorde Pessoal.")
            
            st.divider()
            st.write("⚠️ **Aviso:** A aplicação destes ritmos exige periodização de carga e descanso feita por um profissional.")
            st.markdown(f"[💬 Falar com a Evolution Run](https://api.whatsapp.com/send?phone=5562981045600&text=Oi Raul! Usei a calculadora e quero ser aluno VIP para bater meu RP.)")
            
        except ValueError:
            st.error("Formato inválido. Digite os tempos como 50:00 ou 02:30:00.")
