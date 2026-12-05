import streamlit as st

st.set_page_config(page_title="Evolution Run - Paces", page_icon="🏃", layout="centered")

# CSS Minimalista Premium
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
    .link-comprar {
        font-size: 0.8rem;
        color: #00AEEF;
        text-decoration: none;
        display: block;
        margin-top: -15px;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 class='titulo'>EVOLUTION RUN</h2>", unsafe_allow_html=True)
st.markdown("<div class='subtitulo'>CALCULADORA DE PERFORMANCE</div>", unsafe_allow_html=True)

# --- LISTA DE CÓDIGOS VIP (Adicione ou remova códigos aqui) ---
codigos_validos = [
    "EVOLUTION", 
    "RAUL2026", 
    "EVO001", "EVO002", "EVO003", "EVO004", "EVO005",
    "VIP001", "VIP002", "VIP003", "VIP004", "VIP005"
]

# --- MOTOR MATEMÁTICO ---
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

# --- ENTRADA DE DADOS ---
distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097, "42 km": 42.195}
dist_nome = st.selectbox("Qual foi a distância do teste ou prova?", list(distancias.keys()))

st.markdown("<p style='font-size:0.85rem; color:#aaa; margin-bottom:-10px;'>Digite o tempo direto (Ex: 5000 para 50:00 ou 25612 para 02:56:12)</p>", unsafe_allow_html=True)
tempo_atual = st.text_input("Tempo Realizado", placeholder="Ex: 5000")

# --- ÁREA VIP ---
st.markdown("---")
st.markdown("### 🚀 Projeto Recorde Pessoal (VIP)")
st.write("Descubra os paces exatos de pista e limiar para o seu novo RP.")

col1, col2 = st.columns(2)
with col1:
    tempo_alvo = st.text_input("Tempo Alvo (Opcional)", placeholder="Ex: 4500")
with col2:
    senha_vip = st.text_input("Código de Acesso", type="password", placeholder="Digite o código")

# Link direto para venda no WhatsApp
wpp_venda = "https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Fiz%20meu%20teste%20na%20calculadora.%20Como%20faço%20para%20comprar%20um%20Código%20VIP%20e%20destravar%20meu%20projeto%20de%20Recorde%20Pessoal?"
st.markdown(f"<a href='{wpp_venda}' target='_blank' class='link-comprar'>Não tem código? Clique aqui para liberar.</a>", unsafe_allow_html=True)

# --- PROCESSAMENTO ---
if st.button("CALCULAR MEUS TREINOS", type="primary", use_container_width=True):
    if tempo_atual:
        try:
            minutos_atual = converter_para_minutos(tempo_atual)
            pace_atual_sec = (minutos_atual / distancias[dist_nome]) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[distancias[dist_nome]]
            ref_sec = pace_atual_sec * fator
            
            st.success("Ritmos processados com sucesso!")
            
            st.subheader("🛡️ Fisiologia Atual (Seu Nível Hoje)")
            st.write("Suas zonas baseadas no seu condicionamento atual:")
            
            c1, c2, c3 = st.columns(3)
            c1.metric("Z1 (Regenerativo)", f"{formatar_pace(ref_sec + 75)} a {formatar_pace(ref_sec + 105)}")
            c2.metric("Z2 (Endurance)", f"{formatar_pace(ref_sec + 45)} a {formatar_pace(ref_sec + 75)}")
            c3.metric("Z3 (Tempo Run)", f"{formatar_pace(ref_sec + 25)} a {formatar_pace(ref_sec + 45)}")
            
            c4, c5, c6 = st.columns(3)
            c4.metric("Z4 (Limiar)", f"{formatar_pace(ref_sec + 5)} a {formatar_pace(ref_sec + 20)}")
            c5.metric("Z5 (VO2 Máx)", f"{formatar_pace(ref_sec - 10)} a {formatar_pace(ref_sec + 5)}")
            c6.metric("Z6 (Velocidade)", f"{formatar_pace(ref_sec - 25)} a {formatar_pace(ref_sec - 10)}")
            
            st.write("⏱️ **Passagem na Pista (Hoje):**")
            pace_tiro = ref_sec - 10 
            t1, t2, t3 = st.columns(3)
            t1.metric("Tiro 400m", formatar_pace((pace_tiro / 1000) * 400))
            t2.metric("Tiro 800m", formatar_pace((pace_tiro / 1000) * 800))
            t3.metric("Tiro 1000m", formatar_pace(pace_tiro))
            
            # LÓGICA VIP (Validação pela Lista)
            if tempo_alvo:
                if senha_vip.upper() in codigos_validos:
                    minutos_alvo = converter_para_minutos(tempo_alvo)
                    pace_alvo_sec = (minutos_alvo / distancias[dist_nome]) * 60
                    ref_alvo_sec = pace_alvo_sec * fator
                    
                    st.divider()
                    st.subheader(f"🎯 Projeto {dist_nome} em {formatar_pace(minutos_alvo*60)}")
                    st.write("Para bater seu recorde, busque estes paces nos treinos de alta intensidade:")
                    
                    v1, v2, v3 = st.columns(3)
                    v1.metric("Pace Prova (Alvo)", formatar_pace(pace_alvo_sec))
                    v2.metric("Z4 Alvo (Limiar)", f"{formatar_pace(ref_alvo_sec + 5)} a {formatar_pace(ref_alvo_sec + 20)}")
                    v3.metric("Z5 Alvo (VO2 Máx)", f"{formatar_pace(ref_alvo_sec - 10)} a {formatar_pace(ref_alvo_sec + 5)}")
                    
                    st.write("⏱️ **Passagem na Pista (Para o Novo RP):**")
                    pace_tiro_alvo = ref_alvo_sec - 10 
                    ta1, ta2, ta3 = st.columns(3)
                    ta1.metric("Tiro 400m", formatar_pace((pace_tiro_alvo / 1000) * 400))
                    ta2.metric("Tiro 800m", formatar_pace((pace_tiro_alvo / 1000) * 800))
                    ta3.metric("Tiro 1000m", formatar_pace(pace_tiro_alvo))
                    
                else:
                    st.error("🔒 Código VIP incorreto ou já utilizado.")
            
            st.divider()
            st.write("⚠️ **Aviso:** A aplicação destes ritmos exige periodização feita por um profissional.")
            st.markdown(f"[💬 Falar com a Assessoria](https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Usei%20a%20calculadora%20e%20quero%20começar%20a%20treinar%20com%20vocês.)")
            
        except ValueError:
            st.error("Ops! Não consegui ler os números. Tente digitar como 5000 (para 50 min) ou 25612 (para 2h56).")
