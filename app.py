import streamlit as st

st.set_page_config(page_title="Paces - Raul Romão", page_icon="🏃", layout="wide") # Layout wide aproveita a tela do PC

# CSS Avançado: Responsivo (Grid) para PC e Celular
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;700;900&display=swap');

    * {font-family: 'Montserrat', sans-serif !important;}
    
    [data-testid="stAppViewContainer"] {
        background-color: #0a0a0a;
        color: #ffffff;
    }

    .mobile-title {
        text-align: center; 
        color: #e0e0e0; 
        font-weight: 300; 
        font-size: 1.1rem;
        margin-bottom: 30px;
    }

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
        margin-top: 15px;
        transition: 0.3s;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0, 174, 239, 0.4);
    }

    /* GRID RESPONSIVO PARA AS ZONAS (1 coluna celular, 2 colunas PC) */
    .zonas-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 15px;
        margin-top: 15px;
    }
    .zona-card {
        background: #141414;
        border-left: 5px solid #00AEEF;
        padding: 18px 15px;
        border-radius: 8px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.5);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .zona-info {
        display: flex;
        flex-direction: column;
        width: 65%;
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
        margin-top: 4px;
        line-height: 1.3;
    }
    .zona-pace {
        font-size: 1.4rem;
        font-weight: 900;
        color: #ffffff;
        text-align: right;
        width: 35%;
    }

    /* GRID RESPONSIVO PARA PREDIÇÕES (2 colunas celular, 3 ou 6 PC) */
    .pred-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
        gap: 12px;
        margin-top: 15px;
        margin-bottom: 25px;
    }
    .pred-card {
        background: #1a1a1a;
        border: 1px solid #333;
        border-bottom: 3px solid #00AEEF;
        padding: 15px 10px;
        border-radius: 8px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    }
    .pred-dist {
        color: #aaaaaa;
        font-size: 0.8rem;
        text-transform: uppercase;
        font-weight: 700;
    }
    .pred-time {
        color: #ffffff;
        font-size: 1.2rem;
        font-weight: 900;
        margin-top: 5px;
    }

    /* Avisos e CTA */
    .disclaimer-box {
        background-color: rgba(255, 69, 58, 0.1);
        border-left: 4px solid #FF453A;
        padding: 15px;
        border-radius: 5px;
        margin-top: 15px;
        font-size: 0.85rem;
        color: #ffcccc;
        line-height: 1.5;
    }
    .cta-whatsapp {
        background-color: #25D366;
        color: white;
        text-align: center;
        padding: 18px;
        border-radius: 12px;
        font-weight: 700;
        text-decoration: none;
        display: block;
        margin-top: 20px;
        font-size: 1.1rem;
        transition: 0.3s;
    }
    .cta-whatsapp:hover {
        background-color: #1ebe57;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# Layout Centralizado para os Inputs
col_vazia1, col_centro, col_vazia2 = st.columns([1, 2, 1])

with col_centro:
    try:
        st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
    except:
        st.markdown("<h2 style='text-align:center; color:#00AEEF; font-weight:900;'>RAUL ROMÃO</h2>", unsafe_allow_html=True)
        
    st.markdown("<div class='mobile-title'>Calculadora Inteligente de Paces</div>", unsafe_allow_html=True)

    distancia_teste = st.selectbox("Qual foi a distância do seu teste ou prova?", ["3 km", "5 km", "10 km", "21 km", "42 km"])
    tempo_teste = st.text_input("Tempo Realizado (MM:SS ou HH:MM:SS)", placeholder="Ex: 50:00 ou 03:16:50")
    btn_calcular = st.button("DESCOBRIR MEUS PACES E PREVISÕES")

if btn_calcular:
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

            dist_map = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097, "42 km": 42.195}
            dist_km = dist_map[distancia_teste]
            pace_teste_min_km = tempo_total_min / dist_km
            
            # Fator de conversão aproximado para gerar as zonas baseadas no esforço
            if dist_km == 3: fator_ajuste = 1.06
            elif dist_km == 5: fator_ajuste = 1.0
            elif dist_km == 10: fator_ajuste = 0.93
            elif dist_km == 21.097: fator_ajuste = 0.88
            else: fator_ajuste = 0.84 # Maratona
            
            pace_ref = pace_teste_min_km * fator_ajuste
            
            def format_pace(min_dec):
                m = int(min_dec)
                s = int((min_dec - m) * 60)
                return f"{m:02d}:{s:02d}"

            # --- SESSÃO 1: ZONAS DE TREINO ---
            zonas = [
                {"nome": "Z1 - Regenerativo", "min": pace_ref + 1.20, "max": pace_ref + 1.50, "desc": "Recuperação. Ajuda a limpar o corpo pós-treino forte."},
                {"nome": "Z2 - Endurance", "min": pace_ref + 0.70, "max": pace_ref + 1.10, "desc": "Aqui você constrói sua base aeróbica e queima gordura."},
                {"nome": "Z3 - Tempo Run", "min": pace_ref + 0.30, "max": pace_ref + 0.50, "desc": "Ritmo alvo para sustentar em provas mais longas."},
                {"nome": "Z4 - Limiar", "min": pace_ref + 0.05, "max": pace_ref + 0.15, "desc": "Treina o corpo a suportar o ácido lático. Desconfortável."},
                {"nome": "Z5 - VO2 Máx", "min": pace_ref - 0.15, "max": pace_ref + 0.00, "desc": "Tiros longos para aumentar sua capacidade respiratória."},
                {"nome": "Z6 - Velocidade", "min": pace_ref - 0.35, "max": pace_ref - 0.20, "desc": "Tiros curtos focados na mecânica e economia de corrida."}
            ]
            
            st.markdown("<hr style='border-color: #222; margin-top: 30px;'><h3 style='text-align:center;'>🎯 Suas Zonas de Treino</h3>", unsafe_allow_html=True)
            
            zonas_html = "<div class='zonas-grid'>"
            for z in zonas:
                zonas_html += f"""
                <div class="zona-card">
                    <div class="zona-info">
                        <span class="zona-titulo">{z['nome']}</span>
                        <span class="zona-desc">{z['desc']}</span>
                    </div>
                    <div class="zona-pace">
                        {format_pace(z['min'])}<br><span style="font-size:0.8rem; color:#00AEEF;">até</span> {format_pace(z['max'])}
                    </div>
                </div>
                """
            zonas_html += "</div>"
            st.markdown(zonas_html, unsafe_allow_html=True)

            # --- SESSÃO 2: PREVISÃO DE PROVAS ---
            def prev_tempo(dist_alvo):
                # Fórmula exata de Fadiga
                t_pred_min = tempo_total_min * ((dist_alvo / dist_km) ** 1.06)
                h = int(t_pred_min // 60)
                m = int(t_pred_min % 60)
                s = round((t_pred_min * 60) % 60)
                if s == 60:
                    s = 0
                    m += 1
                if m == 60:
                    m = 0
                    h += 1
                    
                if h > 0: return f"{h:02d}:{m:02d}:{s:02d}"
                return f"{m:02d}:{s:02d}"

            distancias_provas = [
                {"rotulo": "3 KM", "km": 3},
                {"rotulo": "5 KM", "km": 5},
                {"rotulo": "10 KM", "km": 10},
                {"rotulo": "15 KM (S. Silv)", "km": 15},
                {"rotulo": "21 KM (Meia)", "km": 21.097},
                {"rotulo": "42 KM (Maratona)", "km": 42.195}
            ]

            st.markdown("<br><h3 style='text-align:center;'>⏱️ Perspectivas de Prova</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#888; font-size:0.85rem; margin-top:-10px;'>Seu tempo estimado com treinamento específico para a distância:</p>", unsafe_allow_html=True)

            cards_html = "<div class='pred-grid'>"
            for prova in distancias_provas:
                cards_html += f"""
                <div class='pred-card'>
                    <div class='pred-dist'>{prova['rotulo']}</div>
                    <div class='pred-time'>{prev_tempo(prova['km'])}</div>
                </div>
                """
            cards_html += "</div>"
            st.markdown(cards_html, unsafe_allow_html=True)

            # --- SESSÃO 3: AVISO E CAPTAÇÃO ---
            with col_centro:
                st.markdown("<hr style='border-color: #222; margin-top: 40px;'>", unsafe_allow_html=True)
                
                st.markdown("""
                <div class="disclaimer-box">
                    <strong>⚠️ ATENÇÃO: NÚMEROS NÃO TREINAM SOZINHOS.</strong><br>
                    Esses tempos e paces são estimativas matemáticas validadas pela literatura. Porém, tentar seguir isso sozinho sem ajustar a carga, altimetria e descanso pode gerar lesões graves. <b>Um bom resultado exige o acompanhamento de um Profissional de Educação Física.</b>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("<h3 style='text-align:center; margin-top: 30px;'>Pronto para evoluir de verdade?</h3>", unsafe_allow_html=True)
                st.markdown("<p style='text-align:center; color:#aaaaaa; font-size:0.9rem;'>Deixe o planejamento com a gente. Ter um treinador acompanhando sua evolução de perto pelo aplicativo é o atalho seguro para bater seu recorde pessoal.</p>", unsafe_allow_html=True)
                
                # SEU WHATSAPP AQUI
                numero_whatsapp = "+5562981045600" 
                mensagem = "Olá treinador! Usei sua calculadora de paces no Strava e vi minhas estimativas. Gostaria de saber como funciona a consultoria Evolution Run para eu treinar com acompanhamento."
                link_wpp = f"https://api.whatsapp.com/send?phone={numero_whatsapp}&text={mensagem}"
                
                st.markdown(f"""
                <a href="{link_wpp}" target="_blank" class="cta-whatsapp">
                    💬 Treinar com a Evolution Run
                </a>
                """, unsafe_allow_html=True)

        except ValueError:
            st.error("Formato inválido. Use MM:SS (ex: 50:00) ou HH:MM:SS (ex: 03:16:50).")
