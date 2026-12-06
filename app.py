import streamlit as st
import pandas as pd
from datetime import date, timedelta
import math
from fpdf import FPDF

st.set_page_config(page_title="Evolution Run - Periodização", page_icon="🏃", layout="centered")

# CSS Avançado
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stAppViewContainer"] {
        background-color: #0d0d0d;
        color: #ffffff;
    }
    .titulo {
        text-align: center; color: #00AEEF; font-family: 'Montserrat', sans-serif;
        font-weight: 900; margin-bottom: 5px;
    }
    .subtitulo {
        text-align: center; color: #888; font-family: 'Montserrat', sans-serif;
        font-size: 0.9rem; margin-bottom: 20px; letter-spacing: 1px;
    }
    
    button[kind="primary"] {
        background-color: #00AEEF !important; color: white !important; font-weight: 900 !important; 
        border: none !important; height: 60px !important; border-radius: 8px !important; 
        font-size: 16px !important; transition: 0.3s !important; width: 100% !important;
        box-shadow: 0 4px 10px rgba(0, 174, 239, 0.4) !important;
    }
    button[kind="primary"]:hover { background-color: #008CBE !important; transform: translateY(-2px); }
    
    button[kind="secondary"] {
        background: linear-gradient(135deg, #FFD700 0%, #DAA520 100%) !important;
        color: #000000 !important; font-weight: 900 !important; border: none !important; 
        height: 60px !important; border-radius: 8px !important; font-size: 16px !important; 
        transition: 0.3s !important; width: 100% !important; margin-top: 10px !important;
        box-shadow: 0 4px 10px rgba(255, 215, 0, 0.3) !important;
    }
    button[kind="secondary"]:hover { transform: translateY(-2px); }
    
    .link-comprar {
        font-size: 0.85rem; color: #00AEEF; text-decoration: none; display: block;
        margin-top: 5px; margin-bottom: 20px; font-weight: bold; text-align: center;
    }
    
    .evo-table {
        width: 100%; border-collapse: collapse; margin-top: 10px; margin-bottom: 25px;
        background-color: #111111; border-radius: 8px; overflow: hidden;
        box-shadow: 0 4px 10px rgba(0,0,0,0.4);
    }
    .evo-table td { padding: 10px 12px; border-bottom: 1px solid #1e1e1e; vertical-align: middle; }
    .evo-table tr:last-child td { border-bottom: none; }
    
    .z-green { border-left: 5px solid #28a745; }
    .z-yellow { border-left: 5px solid #ffc107; }
    .z-red { border-left: 5px solid #dc3545; }
    .z-blue { border-left: 5px solid #00AEEF; } 
    
    .badge {
        display: inline-block; padding: 2px 6px; border-radius: 4px; font-weight: 900; 
        font-size: 0.7rem; margin-right: 8px; vertical-align: middle;
    }
    .bg-green { background-color: rgba(40, 167, 69, 0.15); color: #28a745; }
    .bg-yellow { background-color: rgba(255, 193, 7, 0.15); color: #ffc107; }
    .bg-red { background-color: rgba(220, 53, 69, 0.15); color: #dc3545; }
    
    .t-name { font-weight: 700; color: #ddd; font-size: 0.9rem; vertical-align: middle; }
    .t-desc { font-size: 0.75rem; color: #777; display: block; margin-top: 2px; line-height: 1.1; }
    .t-pace { font-weight: 900; color: #fff; font-size: 1.05rem; text-align: right; }
    
    .aviso-box {
        background-color: rgba(255,255,255,0.05); padding: 12px; border-radius: 6px; 
        font-size: 0.8rem; color: #aaa; margin-bottom: 25px; line-height: 1.4;
    }
    .disclaimer-planilha {
        background-color: rgba(255, 170, 0, 0.1); border-left: 4px solid #FFAA00;
        padding: 15px; border-radius: 5px; margin-top: 20px; font-size: 0.85rem;
        color: #ffd480; line-height: 1.5;
    }
    
    [data-testid="stDataFrame"] { width: 100%; }
    .streamlit-expanderHeader { font-weight: bold !important; color: #00AEEF !important; }
    </style>
""", unsafe_allow_html=True)

try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 class='titulo'>EVOLUTION RUN</h2>", unsafe_allow_html=True)
st.markdown("<div class='subtitulo'>PERFORMANCE & PERIODIZAÇÃO</div>", unsafe_allow_html=True)

codigos_validos = ["EVOLUTION", "RAUL2026", "EVO001", "EVO002", "EVO003", "VIP001"]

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

distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "15 km": 15, "21 km": 21.097, "42 km": 42.195}

# ==========================================
# SEÇÃO 1: ÁREA GRATUITA
# ==========================================
st.markdown("### 1️⃣ Zonas Atuais (Sua Base Hoje)")
dist_nome = st.selectbox("Qual foi a distância do seu último teste ou prova?", ["3 km", "5 km", "10 km", "21 km", "42 km"], key="dist_gratis")
tempo_atual = st.text_input("Tempo Realizado (Ex: 5000 para 50:00)", placeholder="Ex: 5000", key="tempo_gratis")

btn_gratis = st.button("CALCULAR ZONAS DE TREINO (GRÁTIS)", type="primary", use_container_width=True)

if btn_gratis:
    if tempo_atual:
        try:
            min_atual = converter_para_minutos(tempo_atual)
            dist_km = distancias[dist_nome]
            pace_sec = (min_atual / dist_km) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[dist_km]
            ref_sec = pace_sec * fator
            
            st.success("Cálculo realizado com sucesso!")
            
            st.subheader("🛡️ Tabela de Intensidade (Hoje)")
            tabela_html = f"""
            <table class="evo-table">
                <tr><td class="z-green"><span class="badge bg-green">Z1</span><span class="t-name">Regenerativo</span><span class="t-desc">Intensidade Leve</span></td><td class="t-pace">{formatar_pace(ref_sec + 75)} a {formatar_pace(ref_sec + 105)}</td></tr>
                <tr><td class="z-green"><span class="badge bg-green">Z2</span><span class="t-name">Endurance</span><span class="t-desc">Intensidade Leve</span></td><td class="t-pace">{formatar_pace(ref_sec + 45)} a {formatar_pace(ref_sec + 75)}</td></tr>
                <tr><td class="z-yellow"><span class="badge bg-yellow">Z3</span><span class="t-name">Tempo Run</span><span class="t-desc">Intensidade Moderada</span></td><td class="t-pace">{formatar_pace(ref_sec + 25)} a {formatar_pace(ref_sec + 45)}</td></tr>
                <tr><td class="z-yellow"><span class="badge bg-yellow">Z4</span><span class="t-name">Limiar</span><span class="t-desc">Intensidade Alta</span></td><td class="t-pace">{formatar_pace(ref_sec + 5)} a {formatar_pace(ref_sec + 20)}</td></tr>
                <tr><td class="z-red"><span class="badge bg-red">Z5</span><span class="t-name">VO2 Máx</span><span class="t-desc">Intensidade Muito Alta</span></td><td class="t-pace">{formatar_pace(ref_sec - 10)} a {formatar_pace(ref_sec + 5)}</td></tr>
                <tr><td class="z-red"><span class="badge bg-red">Z6</span><span class="t-name">Velocidade</span><span class="t-desc">Intensidade Crítica</span></td><td class="t-pace">{formatar_pace(ref_sec - 25)} a {formatar_pace(ref_sec - 10)}</td></tr>
            </table>
            """
            st.markdown(tabela_html, unsafe_allow_html=True)
            
            st.subheader("⏱️ Estimativa para Outras Distâncias")
            st.markdown("<p style='font-size:0.85rem; color:#888; margin-top:-10px;'>Estimativa estatística de conclusão em cenário ideal:</p>", unsafe_allow_html=True)
            
            def prev_tempo_prova(dist_alvo):
                t_pred_min = min_atual * ((dist_alvo / dist_km) ** 1.06)
                total_sec = int(round(t_pred_min * 60))
                h, m, s = total_sec // 3600, (total_sec % 3600) // 60, total_sec % 60
                if h > 0: return f"{h:02d}:{m:02d}:{s:02d}"
                return f"{m:02d}:{s:02d}"

            provas_pred = [3, 5, 10, 15, 21.097, 42.195]
            rotulos = ["Prova de 3 KM", "Prova de 5 KM", "Prova de 10 KM", "Prova de 15 KM", "Meia Maratona (21 KM)", "Maratona (42 KM)"]
            
            linhas_pred = "".join([f'<tr><td class="z-blue"><span class="t-name">{r}</span></td><td class="t-pace">{prev_tempo_prova(p)}</td></tr>' for p, r in zip(provas_pred, rotulos)])
            st.markdown(f'<table class="evo-table">{linhas_pred}</table>', unsafe_allow_html=True)
            
            st.markdown("""
            <div class="aviso-box">
                <strong>⚠️ Observação importante:</strong> Os tempos acima são estimativas matemáticas puras. Concluir provas mais longas (como 21km ou 42km) na projeção exata exige volume de treino específico e adaptação muscular prévia, não dependendo apenas de conseguir sustentar o ritmo do seu teste.
            </div>
            """, unsafe_allow_html=True)

        except ValueError:
            st.error("Digite um tempo válido (Ex: 5000 ou 25612).")


# ==========================================
# SEÇÃO 2: ÁREA VIP (OBJETIVO ESPECÍFICO)
# ==========================================
st.markdown("---")
st.markdown("### 🚀 2️⃣ Planejamento Específico (Prova Alvo)")
st.write("Gere a sua periodização completa e baixe o seu arquivo em PDF.")

col1, col2 = st.columns(2)
with col1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado", placeholder="Ex: 4500", key="t_alvo")
    volume_sem = st.number_input("Seu Volume Atual (km/semana)", min_value=15, max_value=120, value=30, step=5)
with col2:
    data_prova = st.date_input("Data da Prova Alvo", min_value=date.today() + timedelta(days=7))
    dias_treino = st.selectbox("Dias de treino atuais/semana", [3, 4, 5, 6])
    
dias_maximos = st.selectbox("Máximo de dias disponíveis/semana", [3, 4, 5, 6, 7], index=[3,4,5,6,7].index(max(3, dias_treino)))

st.markdown("<hr style='border-top: 1px dashed #333; margin: 25px 0px;'>", unsafe_allow_html=True)

senha_vip = st.text_input("🔑 Código VIP", type="password", placeholder="Insira o código liberado pela assessoria")
wpp_venda = "https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Como%20faço%20para%20comprar%20um%20Código%20VIP%20e%20liberar%20meu%20planejamento%20para%20a%20prova%20alvo?"
st.markdown(f"<a href='{wpp_venda}' target='_blank' class='link-comprar'>Não tem um código? Clique aqui para comprar.</a>", unsafe_allow_html=True)

btn_vip = st.button("GERAR PERIODIZAÇÃO COMPLETA (VIP)", type="secondary", use_container_width=True)

if btn_vip:
    if tempo_atual and tempo_alvo:
        if senha_vip.upper() in codigos_validos:
            try:
                min_alvo = converter_para_minutos(tempo_alvo)
                dist_km = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097, "42 km": 42.195}[dist_nome]
                pace_alvo_sec = (min_alvo / dist_km) * 60
                fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[dist_km]
                ref_alvo = pace_alvo_sec * fator
                
                # ZONAS ALVO (Strings para injetar na planilha)
                p_Z1 = f"{formatar_pace(ref_alvo + 75)} a {formatar_pace(ref_alvo + 105)}"
                p_Z2 = f"{formatar_pace(ref_alvo + 45)} a {formatar_pace(ref_alvo + 75)}"
                p_Z3 = f"{formatar_pace(ref_alvo + 25)} a {formatar_pace(ref_alvo + 45)}"
                p_Z4 = f"{formatar_pace(ref_alvo + 5)} a {formatar_pace(ref_alvo + 20)}"
                p_Z5 = f"{formatar_pace(ref_alvo - 10)} a {formatar_pace(ref_alvo + 5)}"
                
                pace_tiro = ref_alvo - 10
                p_T400 = formatar_pace((pace_tiro / 1000) * 400)
                p_T1000 = formatar_pace(pace_tiro)
                
                dias_restantes = (data_prova - date.today()).days
                semanas_totais = math.ceil(dias_restantes / 7)
                
                st.success(f"Código validado! Faltam {semanas_totais} semanas para a sua prova.")
                
                st.divider()
                st.subheader(f"🎯 Zonas de Treinamento (Alvo)")
                z1, z2, z3 = st.columns(3)
                z1.metric("Z1 Alvo (Leve)", p_Z1)
                z2.metric("Z2 Alvo (Endurance)", p_Z2)
                z3.metric("Z3 Alvo (Tempo)", p_Z3)
                
                z4, z5, z6 = st.columns(3)
                z4.metric("Z4 Alvo (Limiar)", p_Z4)
                z5.metric("Z5 Alvo (VO2 Máx)", p_Z5)
                z6.metric("Pace Alvo (Prova)", formatar_pace(pace_alvo_sec))
                
                st.divider()
                st.subheader("📅 Periodização Detalhada")
                
                ciclo_exibicao = min(semanas_totais, 20) 
                
                # VARIÁVEL PARA O PDF
                dados_pdf = []
                
                for sem in range(1, ciclo_exibicao + 1):
                    semanas_faltando = ciclo_exibicao - sem
                    
                    if semanas_faltando <= 1:
                        fase = "Polimento (Prova!)"
                        v_sem = round(volume_sem * (0.4 if semanas_faltando == 0 else 0.65))
                    elif sem <= (ciclo_exibicao * 0.4):
                        fase = "Base Aerobica"
                        v_sem = round(volume_sem * (1 + (sem * 0.05))) 
                    else:
                        fase = "Fase Especifica"
                        v_sem = round(volume_sem * 1.25) 
                        
                    dias_usados = min(dias_maximos, dias_treino + (1 if v_sem > volume_sem * 1.15 and dias_treino < dias_maximos else 0))
                    
                    if dias_usados == 3:
                        v_dia1 = max(3, round(v_sem * 0.25))
                        v_dia2 = max(4, round(v_sem * 0.35))
                        v_dia3 = max(5, v_sem - v_dia1 - v_dia2)
                        aq_dq = 1.5 if v_sem < 30 else 2
                        
                        tabela = [
                            {"Dia": "Treino 1", "Total": f"{v_dia1}km", "Estrutura": f"{aq_dq}km Aq ({p_Z1}) + {max(1, v_dia1-(aq_dq*2))}km Especifico ({p_Z2}) + {aq_dq}km Desaq ({p_Z1})"},
                            {"Dia": "Treino 2", "Total": f"{v_dia2}km", "Estrutura": f"{aq_dq}km Aq ({p_Z1}) + {max(1, v_dia2-(aq_dq*2))}km Forte ({p_Z4}) + {aq_dq}km Desaq ({p_Z1})"},
                            {"Dia": "Treino 3", "Total": f"{v_dia3}km", "Estrutura": f"{aq_dq}km Aq ({p_Z1}) + {max(2, v_dia3-(aq_dq*2))}km Longo ({p_Z2}) + {aq_dq}km Desaq ({p_Z1})"}
                        ]
                    elif dias_usados == 4:
                        v_dia1 = max(3, round(v_sem * 0.20))
                        v_dia2 = max(4, round(v_sem * 0.30))
                        v_dia3 = max(3, round(v_sem * 0.15))
                        v_dia4 = max(5, v_sem - v_dia1 - v_dia2 - v_dia3)
                        aq_dq = 1.5 if v_sem < 40 else 2
                        
                        tabela = [
                            {"Dia": "Treino 1", "Total": f"{v_dia1}km", "Estrutura": f"{aq_dq}km Aq ({p_Z1}) + {max(1, v_dia1-(aq_dq*2))}km Leve ({p_Z2}) + {aq_dq}km Desaq ({p_Z1})"},
                            {"Dia": "Treino 2", "Total": f"{v_dia2}km", "Estrutura": f"{aq_dq}km Aq ({p_Z1}) + Tiros de 1km ({p_T1000}) + {aq_dq}km Desaq ({p_Z1})"},
                            {"Dia": "Treino 3", "Total": f"{v_dia3}km", "Estrutura": f"1km Aq ({p_Z1}) + {max(1, v_dia3-2)}km Leve ({p_Z1}) + 1km Desaq ({p_Z1})"},
                            {"Dia": "Treino 4", "Total": f"{v_dia4}km", "Estrutura": f"{aq_dq}km Aq ({p_Z1}) + {max(2, v_dia4-(aq_dq*2))}km Longo ({p_Z2}) + {aq_dq}km Desaq ({p_Z1})"}
                        ]
                    else:
                        v_dia1 = max(3, round(v_sem * 0.15))
                        v_dia2 = max(4, round(v_sem * 0.25))
                        v_dia3 = max(3, round(v_sem * 0.15))
                        v_dia4 = max(3, round(v_sem * 0.15))
                        v_dia5 = max(5, v_sem - v_dia1 - v_dia2 - v_dia3 - v_dia4)
                        aq_dq = 2
                        
                        tabela = [
                            {"Dia": "Treino 1", "Total": f"{v_dia1}km", "Estrutura": f"Soltura continua ({p_Z1})"},
                            {"Dia": "Treino 2", "Total": f"{v_dia2}km", "Estrutura": f"{aq_dq}km Aq ({p_Z1}) + Tiros 1km ({p_T1000}) + {aq_dq}km Desaq ({p_Z1})"},
                            {"Dia": "Treino 3", "Total": f"{v_dia3}km", "Estrutura": f"1km Aq ({p_Z1}) + {max(1, v_dia3-2)}km Leve ({p_Z2}) + 1km Desaq ({p_Z1})"},
                            {"Dia": "Treino 4", "Total": f"{v_dia4}km", "Estrutura": f"1km Aq ({p_Z1}) + {max(1, v_dia4-2)}km Leve ({p_Z1}) + 1km Desaq ({p_Z1})"},
                            {"Dia": "Treino 5", "Total": f"{v_dia5}km", "Estrutura": f"{aq_dq}km Aq ({p_Z1}) + {max(2, v_dia5-(aq_dq*2))}km Longo ({p_Z2}) + {aq_dq}km Desaq ({p_Z1})"}
                        ]
                        if dias_usados >= 6:
                            tabela.insert(3, {"Dia": "Extra", "Total": "5km", "Estrutura": f"Regenerativo ({p_Z1})"})
                    
                    dados_pdf.append({"semana": sem, "fase": fase, "volume": v_sem, "treinos": tabela})
                    
                    with st.expander(f"Semana {sem} - {fase} | Volume: {v_sem} km"):
                        st.dataframe(pd.DataFrame(tabela), hide_index=True)

                # ==========================================
                # GERAÇÃO DO ARQUIVO PDF (CORRIGIDO PARA LARGURA W=190)
                # ==========================================
                st.markdown("<hr style='border-top: 1px dashed #333; margin: 30px 0px;'>", unsafe_allow_html=True)
                st.subheader("📥 Download da Planilha Completa")
                st.write("Baixe seu planejamento em PDF para guardar ou imprimir.")
                
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", 'B', 16)
                pdf.set_text_color(0, 174, 239)
                pdf.cell(190, 10, "EVOLUTION RUN - PLANILHA VIP", ln=True, align='C')
                
                pdf.set_font("Arial", '', 12)
                pdf.set_text_color(50, 50, 50)
                pdf.cell(190, 8, f"Objetivo: {dist_nome} em {tempo_alvo}", ln=True, align='C')
                pdf.cell(190, 8, f"Data da Prova: {data_prova.strftime('%d/%m/%Y')} ({semanas_totais} semanas)", ln=True, align='C')
                pdf.ln(5)
                
                # Zonas no PDF
                pdf.set_font("Arial", 'B', 11)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(190, 8, "RITMOS ALVO (PACES):", ln=True)
                pdf.set_font("Arial", '', 10)
                pdf.cell(190, 6, f"- Leve / Regenerativo (Z1/Z2): {p_Z1} / {p_Z2}", ln=True)
                pdf.cell(190, 6, f"- Moderado / Limiar (Z3/Z4): {p_Z3} / {p_Z4}", ln=True)
                pdf.cell(190, 6, f"- Tiros / Pista (Z5): {p_Z5} | Ref: {p_T1000} (1000m)", ln=True)
                pdf.ln(5)
                
                # Treinos no PDF (LARGURA FIXADA PARA NÃO QUEBRAR)
                for sem_info in dados_pdf:
                    pdf.set_font("Arial", 'B', 11)
                    pdf.set_fill_color(240, 240, 240)
                    pdf.cell(190, 8, f"Semana {sem_info['semana']} - {sem_info['fase']} | Volume: {sem_info['volume']}km", border=1, ln=True, fill=True)
                    
                    pdf.set_font("Arial", '', 9)
                    for tr in sem_info['treinos']:
                        # Texto blindado contra caracteres especiais
                        texto_treino = f"{tr['Dia']} ({tr['Total']}): {tr['Estrutura']}"
                        texto_limpo = texto_treino.replace("é", "e").replace("á", "a").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ç", "c").replace("ã", "a").replace("õ", "o")
                        
                        pdf.multi_cell(190, 6, texto_limpo)
                    pdf.ln(3)
                
                pdf.ln(5)
                pdf.set_font("Arial", 'I', 8)
                pdf.set_text_color(150, 150, 150)
                pdf.multi_cell(190, 5, "AVISO: Esta e uma planilha estatica e preditiva. Para minimizar riscos de lesoes e ter uma evolucao monitorada, realize o acompanhamento direto com um Profissional de Educacao Fisica.")
                
                pdf_bytes = pdf.output(dest='S').encode('latin-1')
                
                st.download_button(
                    label="📄 CLIQUE AQUI PARA BAIXAR O PDF",
                    data=pdf_bytes,
                    file_name="EvolutionRun_Planilha_VIP.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
                
                st.markdown("""
                <div class="disclaimer-planilha">
                    <strong>⚠️ ATENÇÃO: AUTO-REGULAÇÃO E RISCOS</strong><br>
                    Esta periodização é matemática e estática. A planilha não sabe se você dormiu mal, se teve um dia estressante, se gripou ou se sentiu uma dor na canela.<br><br>
                    <strong>Para um ajuste humanizado, análise de fadiga e segurança no seu Recorde Pessoal, o acompanhamento de um Profissional de Educação Fisica é indispensável.</strong>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"[💬 Fazer Assessoria Online com a Evolution Run](https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Gerei%20minha%20periodização%20VIP.%20Gostaria%20de%20dar%20o%20próximo%20passo%20com%20vocês%20no%20Sisrun.)")
                
            except ValueError:
                st.error("Erro nos números. Certifique-se de preencher o tempo inicial e o tempo alvo.")
        else:
            st.error("🔒 Código VIP incorreto ou inválido. Tente novamente ou adquira um passe.")
    else:
        st.warning("⚠️ Preencha a Distância, seu Tempo Atual e seu Tempo Alvo para o cálculo VIP funcionar.")
