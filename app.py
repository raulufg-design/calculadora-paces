import streamlit as st

st.set_page_config(page_title="Paces - Evolution Run", page_icon="🏃", layout="centered")

# CSS Minimalista Premium (Clean e Elegante)
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;500;700;900&display=swap');

    * {font-family: 'Montserrat', sans-serif !important;}
    
    [data-testid="stAppViewContainer"] {
        background-color: #050505; /* Preto absoluto quase liso */
        color: #ffffff;
    }

    /* Título sutil */
    .mobile-title {
        text-align: center; 
        color: #888888; 
        font-weight: 500; 
        font-size: 0.95rem;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 30px;
    }

    /* Botão Principal Minimalista */
    .stButton > button {
        background-color: #00AEEF;
        color: white;
        font-weight: 700;
        border: none;
        width: 100%;
        height: 55px;
        border-radius: 8px;
        font-size: 16px;
        letter-spacing: 1px;
        transition: 0.3s;
    }
    .stButton > button:hover {
        background-color: #008CBE;
    }

    /* Container Minimalista das Zonas */
    .zona-card {
        background: #111111;
        padding: 16px 20px;
        border-radius: 12px;
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-left: 4px solid #00AEEF; /* Um toque sutil de cor */
    }
    .zona-info {
        display: flex;
        flex-direction: column;
        width: 60%;
    }
    .zona-titulo {
        color: #ffffff;
        font-weight: 700;
        font-size: 1rem;
    }
    .zona-desc {
        color: #666666;
        font-size: 0.75rem;
        margin-top: 2px;
    }
    .zona-pace {
        font-size: 1.3rem;
        font-weight: 900;
        color: #00AEEF;
        text-align: right;
    }

    /* Container Minimalista das Predições */
    .pred-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr); /* 2 colunas travadas para celular */
        gap: 10px;
        margin-bottom: 30px;
    }
    .pred-card {
        background: #111111;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
    }
    .pred-dist {
        color: #666666;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 1px;
    }
    .pred-time {
        color: #ffffff;
        font-size: 1.2rem;
        font-weight: 900;
        margin-top: 2px;
    }

    /* Caixas de Texto Nativas do Streamlit mais escuras */
    div[data-baseweb="select"] > div, div[data-baseweb="input"] > div {
        background-color: #111111;
        border: 1px solid #333333;
        border-radius: 8px;
    }
    
    /* CTA do WhatsApp */
    .cta-whatsapp {
        background-color: #25D366;
        color: #000000;
        text-align: center;
        padding: 16px;
        border-radius: 8px;
        font-weight: 700;
        text-decoration: none;
        display: block;
        margin-top: 20px;
        font-size: 1rem;
        letter-spacing: 0.5px;
    }
    </style>
""", unsafe_allow_html=True)

try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 style='text-align:center; color:#00AEEF; font-weight:900;'>RAUL ROMÃO</h2>", unsafe_allow_html=True)
    
st.markdown("<div class='mobile-title'>Calculadora de Performance</div>", unsafe_allow_html=True)

# Layout de Entradas
distancia_teste = st.selectbox("Distância do seu último teste ou prova", ["3 km", "5 km", "10 km", "21 km", "42 km"])
tempo_teste = st.text_input("Tempo Realizado", placeholder="Ex: 50:00 ou 03:16:50")

if st.button("GERAR MEUS DADOS"):
    if tempo_teste:
        try:
            # Novo sistema anti-erro para ler o tempo (Aceita pontos, vírgulas ou apenas números)
            t_str = str(tempo_teste).replace('.', ':').replace(',', ':').strip()
            partes = t_str.split(':')
            
            if len(partes) == 1:
                tempo_total_min = float(partes[0])
            elif len(partes) == 2:
                tempo_total_min = int(partes[0]) + int(partes[1])/60
            elif len(partes) == 3:
                tempo_total_min = int(partes[0])*60 + int(partes[1]) + int(partes[2])/60
            else:
                raise ValueError

            # Conversão direta para SEGUNDOS para não dar erro matemático de decimais
            dist_map = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097, "42 km": 42.195}
            dist_km = dist_map[distancia_teste]
            pace_teste_min = tempo_total_min / dist_km
            pace_teste_sec = pace_teste_min * 60
            
            # Fator de Riegel para normalizar esforço na 5K
            fator_ajuste = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}
            pace_ref_sec = pace_teste_sec * fator_ajuste[dist_km]
            
            # Função limpa de formatação de Segundos para MM:SS
            def fmt(s):
                m = int(s // 60)
                sc = int(s % 60)
                return f"{m:02d}:{sc:02d}"

            zonas = [
                {"nome": "Z1 - Regenerativo", "min": pace_ref_sec + 75, "max": pace_ref_sec + 105, "desc": "Recuperação celular pós-treino."},
                {"nome": "Z2 - Endurance", "min": pace_ref_sec + 45, "max": pace_ref_sec + 75, "desc": "Base aeróbica e queima de gordura."},
                {"nome": "Z3 - Tempo Run", "min": pace_ref_sec + 25, "max": pace_ref_sec + 45, "desc": "Ritmo alvo e sustentação."},
                {"nome": "Z4 - Limiar", "min": pace_ref_sec + 5, "max": pace_ref_sec + 20, "desc": "Treino de resistência ao lactato."},
                {"nome": "Z5 - VO2 Máx", "min": pace_ref_sec - 10, "max": pace_ref_sec + 5, "desc": "Tiros longos e capacidade pulmonar."},
                {"nome": "Z6 - Velocidade", "min": pace_ref_sec - 25, "max": pace_ref_sec - 10, "desc": "Tiros curtos e economia de corrida."}
            ]
            
            st.markdown("<br><h4 style='text-align:center; color:#ffffff; font-weight:700;'>ZONAS DE TREINO</h4>", unsafe_allow_html=True)
            
            # Gerador da lista minimalista
            zonas_html = "<div>"
            for z in zonas:
                zonas_html += f"""
                <div class="zona-card">
                    <div class="zona-info">
                        <span class="zona-titulo">{z['nome']}</span>
                        <span class="zona-desc">{z['desc']}</span>
                    </div>
                    <div class="zona-pace">
                        {fmt(z['min'])}<br><span style="font-size:0.75rem; color:#666; font-weight:500;">a</span> {fmt(z['max'])}
                    </div>
                </div>
                """
            zonas_html += "</div>"
            st.markdown(zonas_html, unsafe_allow_html=True)

            # --- SESSÃO 2: PREVISÃO EXATA DE PROVAS ---
            def prev_tempo(dist_alvo):
                t_pred_min = tempo_total_min * ((dist_alvo / dist_km) ** 1.06)
                h = int(t_pred_min // 60)
                m = int(t_pred_min % 60)
                s = round((t_pred_min * 60) % 60)
                if s == 60:
                    s, m = 0, m + 1
                if m == 60:
                    m, h = 0, h + 1
                if h > 0: return f"{h:02d}:{m:02d}:{s:02d}"
                return f"{m:02d}:{s:02d}"

            distancias = [
                {"rotulo": "5 KM", "km": 5}, {"rotulo": "10 KM", "km": 10},
                {"rotulo": "15 KM", "km": 15}, {"rotulo": "21 KM (MEIA)", "km": 21.097},
                {"rotulo": "42 KM (MARATONA)", "km": 42.195}
            ]

            st.markdown("<br><h4 style='text-align:center; color:#ffffff; font-weight:700;'>PREVISÃO DE PROVA</h4>", unsafe_allow_html=True)

            cards_html = "<div class='pred-grid'>"
            for p in distancias:
                cards_html += f"""
                <div class='pred-card'>
                    <div class='pred-dist'>{p['rotulo']}</div>
                    <div class='pred-time'>{prev_tempo(p['km'])}</div>
                </div>
                """
            cards_html += "</div>"
            st.markdown(cards_html, unsafe_allow_html=True)

            # --- SESSÃO 3: FUNIL EVOLUTION RUN ---
            st.markdown("<hr style='border-color: #222; margin-top: 20px;'>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#aaaaaa; font-size:0.85rem; line-height:1.4;'>⚠️ <b>ATENÇÃO:</b> Esses ritmos são estimativas da literatura. Tentar segui-los sem o volume e os descansos corretos gera alto risco de lesão. O rendimento real exige a periodização de um Profissional.</p>", unsafe_allow_html=True)
            
            # ATENÇÃO: COLOQUE SEU WHATSAPP REAL AQUI
            numero_whatsapp = "+5562981045600" 
            mensagem = "Olá Raul! Calculei meus paces pelo seu site no Strava. Como funciona a consultoria da Evolution Run para eu ter acompanhamento?"
            link_wpp = f"https://api.whatsapp.com/send?phone={numero_whatsapp}&text={mensagem}"
            
            st.markdown(f"""
            <a href="{link_wpp}" target="_blank" class="cta-whatsapp">
                TREINAR COM A EVOLUTION RUN
            </a>
            """, unsafe_allow_html=True)

        except ValueError:
            st.error("Formato inválido. Digite apenas números como 50:00 ou 03:16:50.")
