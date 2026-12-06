import streamlit as st
import pandas as pd
from datetime import date, timedelta
import math
from fpdf import FPDF

st.set_page_config(page_title="Evolution Run - Periodização", page_icon="🏃", layout="centered")

# CSS Avançado e Cards de Treino
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stAppViewContainer"] { background-color: #0d0d0d; color: #ffffff; }
    .titulo { text-align: center; color: #00AEEF; font-family: 'Montserrat', sans-serif; font-weight: 900; margin-bottom: 5px; }
    .subtitulo { text-align: center; color: #888; font-family: 'Montserrat', sans-serif; font-size: 0.9rem; margin-bottom: 20px; letter-spacing: 1px; }
    
    button[kind="primary"] { background-color: #00AEEF !important; color: white !important; font-weight: 900 !important; border: none !important; height: 60px !important; border-radius: 8px !important; font-size: 16px !important; transition: 0.3s !important; width: 100% !important; box-shadow: 0 4px 10px rgba(0, 174, 239, 0.4) !important; }
    button[kind="primary"]:hover { background-color: #008CBE !important; transform: translateY(-2px); }
    
    button[kind="secondary"] { background: linear-gradient(135deg, #FFD700 0%, #DAA520 100%) !important; color: #000000 !important; font-weight: 900 !important; border: none !important; height: 60px !important; border-radius: 8px !important; font-size: 16px !important; transition: 0.3s !important; width: 100% !important; margin-top: 10px !important; box-shadow: 0 4px 10px rgba(255, 215, 0, 0.3) !important; }
    button[kind="secondary"]:hover { transform: translateY(-2px); }
    
    .link-comprar { font-size: 0.85rem; color: #00AEEF; text-decoration: none; display: block; margin-top: 5px; margin-bottom: 20px; font-weight: bold; text-align: center; }
    
    .evo-table { width: 100%; border-collapse: collapse; margin-top: 10px; margin-bottom: 25px; background-color: #111111; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 10px rgba(0,0,0,0.4); }
    .evo-table td { padding: 10px 12px; border-bottom: 1px solid #1e1e1e; vertical-align: middle; }
    .evo-table tr:last-child td { border-bottom: none; }
    
    .z-green { border-left: 5px solid #28a745; }
    .z-yellow { border-left: 5px solid #ffc107; }
    .z-red { border-left: 5px solid #dc3545; }
    .z-blue { border-left: 5px solid #00AEEF; } 
    
    .badge { display: inline-block; padding: 2px 6px; border-radius: 4px; font-weight: 900; font-size: 0.7rem; margin-right: 8px; vertical-align: middle; }
    .bg-green { background-color: rgba(40, 167, 69, 0.15); color: #28a745; }
    .bg-yellow { background-color: rgba(255, 193, 7, 0.15); color: #ffc107; }
    .bg-red { background-color: rgba(220, 53, 69, 0.15); color: #dc3545; }
    
    .t-name { font-weight: 700; color: #ddd; font-size: 0.9rem; vertical-align: middle; }
    .t-desc { font-size: 0.75rem; color: #777; display: block; margin-top: 2px; line-height: 1.1; }
    .t-pace { font-weight: 900; color: #fff; font-size: 1.05rem; text-align: right; }
    
    /* QUADRADINHOS DE TREINO (CARDS) */
    .treino-card { background-color: #1a1a1a; padding: 15px; border-radius: 8px; border-top: 4px solid #00AEEF; margin-bottom: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.3);}
    .tc-dia { font-weight: 900; color: #00AEEF; font-size: 1.1rem; text-transform: uppercase; margin-bottom: 5px;}
    .tc-vol { font-weight: 700; color: #fff; font-size: 0.9rem; margin-bottom: 8px;}
    .tc-desc { color: #ccc; font-size: 0.85rem; line-height: 1.5; }
    
    .aviso-box { background-color: rgba(255,255,255,0.05); padding: 12px; border-radius: 6px; font-size: 0.8rem; color: #aaa; margin-bottom: 25px; line-height: 1.4; }
    .disclaimer-planilha { background-color: rgba(255, 170, 0, 0.1); border-left: 4px solid #FFAA00; padding: 15px; border-radius: 5px; margin-top: 20px; font-size: 0.85rem; color: #ffd480; line-height: 1.5; }
    
    .streamlit-expanderHeader { font-weight: bold !important; color: #00AEEF !important; }
    </style>
""", unsafe_allow_html=True)

# Layout Original do Site
try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 class='titulo'>EVOLUTION RUN</h2>", unsafe_allow_html=True)
st.markdown("<div class='subtitulo'>PERFORMANCE & PERIODIZAÇÃO</div>", unsafe_allow_html=True)

codigos_validos = ["EVOLUTION", "RAUL2026", "EVO001", "EVO002", "EVO003", "VIP001"]
dias_semana_ordem = {"Segunda": 0, "Terça": 1, "Quarta": 2, "Quinta": 3, "Sexta": 4, "Sábado": 5, "Domingo": 6}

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

# Escalonamento Inteligente de Aquecimento/Desaquecimento
def calc_aq_dq(volume_do_dia):
    if volume_do_dia <= 6: return 1.0
    elif volume_do_dia <= 12: return 1.5
    else: return 2.0

distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "15 km": 15, "21 km": 21.097, "42 km": 42.195}

# ==========================================
# SEÇÃO 1: ÁREA GRATUITA
# ==========================================
st.markdown("### 1️⃣ Zonas Atuais (Sua Base Hoje)")
dist_nome = st.selectbox("Qual foi a distância do seu último teste ou prova?", ["3 km", "5 km", "10 km", "21 km", "42 km"], key="dist_gratis")
tempo_atual = st.text_input("Tempo Realizado", placeholder="Ex: 5000", key="tempo_gratis")
st.caption("Pode digitar direto (ex: 5000). O sistema converterá automaticamente para 50:00 nos relatórios.")

if st.button("CALCULAR ZONAS DE TREINO (GRÁTIS)", type="primary", use_container_width=True):
    if tempo_atual:
        try:
            min_atual = converter_para_minutos(tempo_atual)
            dist_km = distancias[dist_nome]
            pace_sec = (min_atual / dist_km) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[dist_km]
            ref_sec = pace_sec * fator
            
            st.success(f"Cálculo realizado! Tempo detectado: {formatar_pace(min_atual*60)}.")
            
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
            
            st.markdown("<div class='aviso-box'><strong>⚠️ Observação:</strong> Os tempos acima são estimativas matemáticas ideais. Provas longas exigem adaptação muscular específica.</div>", unsafe_allow_html=True)
        except ValueError:
            st.error("Digite um tempo válido.")

# ==========================================
# SEÇÃO 2: ÁREA VIP (OBJETIVO ESPECÍFICO)
# ==========================================
st.markdown("---")
st.markdown("### 🚀 2️⃣ Planejamento Específico (Prova Alvo)")
st.write("Configure sua rotina e gere o macrociclo científico detalhado.")

c1, c2 = st.columns(2)
with c1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado", placeholder="Ex: 4500", key="t_alvo")
    volume_sem = st.number_input("Volume Atual (km/semana)", min_value=15, max_value=120, value=30, step=5)
with c2:
    data_prova = st.date_input("Data da Prova Alvo", min_value=date.today() + timedelta(days=7))

st.write("**Dias e Frequência de Treino:**")
c3, c4 = st.columns(2)
with c3:
    dias_semana_opcoes = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
    dias_selecionados = st.multiselect("Dias que você treina (Marque todos):", dias_semana_opcoes, default=["Terça", "Quinta", "Sábado"])
with c4:
    dia_longo = None
    if dias_selecionados:
        dia_longo = st.selectbox("Qual será o Dia do Longo?", dias_selecionados, index=len(dias_selecionados)-1)

st.markdown("<hr style='border-top: 1px dashed #333; margin: 25px 0px;'>", unsafe_allow_html=True)
senha_vip = st.text_input("🔑 Código VIP", type="password", placeholder="Insira o código da assessoria")
wpp_venda = "https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Quero%20comprar%20um%20Código%20VIP%20para%20minha%20planilha."
st.markdown(f"<a href='{wpp_venda}' target='_blank' class='link-comprar'>Não tem um código? Clique aqui para comprar.</a>", unsafe_allow_html=True)

if st.button("GERAR PERIODIZAÇÃO COMPLETA (VIP)", type="secondary", use_container_width=True):
    if tempo_atual and tempo_alvo and dias_selecionados and dia_longo:
        if senha_vip.upper() in codigos_validos:
            try:
                min_atual = converter_para_minutos(tempo_atual)
                min_alvo = converter_para_minutos(tempo_alvo)
                dist_km = distancias[dist_nome]
                pace_alvo_sec = (min_alvo / dist_km) * 60
                fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[dist_km]
                ref_alvo = pace_alvo_sec * fator
                
                # ZONAS ALVO (Apenas os Paces para a Planilha)
                p_Z1 = f"{formatar_pace(ref_alvo + 75)} a {formatar_pace(ref_alvo + 105)}"
                p_Z2 = f"{formatar_pace(ref_alvo + 45)} a {formatar_pace(ref_alvo + 75)}"
                p_Z3 = f"{formatar_pace(ref_alvo + 25)} a {formatar_pace(ref_alvo + 45)}"
                p_Z4 = f"{formatar_pace(ref_alvo + 5)} a {formatar_pace(ref_alvo + 20)}"
                p_Z5 = f"{formatar_pace(ref_alvo - 10)} a {formatar_pace(ref_alvo + 5)}"
                p_Z6 = f"{formatar_pace(ref_alvo - 25)} a {formatar_pace(ref_alvo - 10)}"
                
                dias_restantes = (data_prova - date.today()).days
                semanas_totais = math.ceil(dias_restantes / 7)
                
                st.success(f"Projeto liberado! Faltam {semanas_totais} semanas para a prova.")
                st.divider()
                st.subheader("📅 Periodização Científica (Regra 80/20)")
                
                dias_ordenados = sorted(dias_selecionados, key=lambda x: dias_semana_ordem[x])
                outros_dias = [d for d in dias_ordenados if d != dia_longo]
                
                ciclo_exibicao = min(semanas_totais, 20) 
                dados_pdf = []
                
                for sem in range(1, ciclo_exibicao + 1):
                    semanas_faltando = ciclo_exibicao - sem
                    
                    if semanas_faltando <= 1:
                        fase = "Polimento (Tapering)"
                        v_sem = round(volume_sem * (0.4 if semanas_faltando == 0 else 0.65))
                        treino_forte = f"Bloco Limiar: Z4 ({p_Z4})"
                    elif sem <= (ciclo_exibicao * 0.35):
                        fase = "Base Aeróbica"
                        v_sem = round(volume_sem * (1 + (sem * 0.05))) 
                        treino_forte = f"Fartlek: 1' Forte (Z4/Z5) / 1' Leve ({p_Z1})"
                    else:
                        fase = "Fase Específica"
                        v_sem = round(volume_sem * 1.25) 
                        if sem % 2 == 0:
                            treino_forte = f"Tiros: 400m ({p_Z5}) c/ 1' rec"
                        else:
                            treino_forte = f"Tiros: 800m ({p_Z5}) c/ 2' rec"
                        if semanas_faltando == 3: # Pico
                            treino_forte = f"Tiros Longos: 1000m ({p_Z4}) c/ 2'30\" rec"
                    
                    tabela = []
                    vol_longo = max(4, round(v_sem * 0.35))
                    
                    # LOGICA LONGOS BLOCADOS
                    aq_long = calc_aq_dq(vol_longo)
                    if fase == "Fase Específica" and vol_longo >= 14:
                        bloco = math.floor(vol_longo * 0.6) # 60% do longo em Z3/Z4
                        estr_longo = f"{aq_long}km Aq ({p_Z1}) + {bloco}km Bloco Z3 ({p_Z3}) + {vol_longo-aq_long-bloco}km Desaq ({p_Z1})"
                    else:
                        estr_longo = f"{aq_long}km Aq ({p_Z1}) + {vol_longo - 2*aq_long}km Z2 ({p_Z2}) + {aq_long}km Desaq ({p_Z1})"

                    # DISTRIBUIÇÃO DIÁRIA (REGRA 80/20)
                    if len(dias_ordenados) <= 2:
                        tabela.append({"Dia": dia_longo, "Treino": f"{v_sem}km", "Estrutura": estr_longo})
                        if len(outros_dias) == 1:
                            aq = calc_aq_dq(v_sem - vol_longo)
                            tabela.append({"Dia": outros_dias[0], "Treino": f"{v_sem - vol_longo}km", "Estrutura": f"{aq}km Aq ({p_Z1}) + {treino_forte} + {aq}km Desaq ({p_Z1})"})
                    else:
                        vol_forte = max(3, round(v_sem * 0.20)) # 20% do volume na intensidade
                        vol_restante = v_sem - vol_longo - vol_forte
                        
                        aq_f = calc_aq_dq(vol_forte)
                        
                        if len(outros_dias) >= 1:
                            tabela.append({"Dia": outros_dias[0], "Treino": f"{vol_forte}km", "Estrutura": f"{aq_f}km Aq ({p_Z1}) + {treino_forte} + {aq_f}km Desaq ({p_Z1})"})
                        if len(outros_dias) >= 2:
                            vol_leve = max(2, round(vol_restante / (len(outros_dias)-1)))
                            for d_extra in outros_dias[1:]:
                                # Rodagem leve contínua, sem blocos separados
                                tabela.append({"Dia": d_extra, "Treino": f"{vol_leve}km", "Estrutura": f"Rodagem Contínua em Z1/Z2 ({p_Z1})"})
                        
                        tabela.append({"Dia": dia_longo, "Treino": f"{vol_longo}km", "Estrutura": estr_longo})
                    
                    tabela = sorted(tabela, key=lambda x: dias_semana_ordem[x["Dia"]])
                    dados_pdf.append({"semana": sem, "fase": fase, "volume": v_sem, "treinos": tabela})
                    
                    # RENDERIZAÇÃO EM QUADRADINHOS (CARDS) NA TELA
                    with st.expander(f"Semana {sem} - {fase} | Volume: {v_sem} km"):
                        html_treinos = ""
                        for tr in tabela:
                            html_treinos += f"""
                            <div class='treino-card'>
                                <div class='tc-dia'>{tr['Dia']}</div>
                                <div class='tc-vol'>Total do Dia: {tr['Treino']}</div>
                                <div class='tc-desc'>{tr['Estrutura']}</div>
                            </div>
                            """
                        st.markdown(html_treinos, unsafe_allow_html=True)

                # ==========================================
                # GERAÇÃO DO PDF - IDENTIDADE VISUAL
                # ==========================================
                st.markdown("<hr style='border-top: 1px dashed #333; margin: 30px 0px;'>", unsafe_allow_html=True)
                st.subheader("📥 Download da Planilha PDF")
                
                pdf = FPDF()
                pdf.add_page()
                
                # Tenta colocar a Logo, se não achar, escreve o texto
                try:
                    pdf.image("RAUL ROMÃO PNG 2.png", x=85, y=10, w=40)
                    pdf.ln(35)
                except:
                    pdf.set_font("Arial", 'B', 24)
                    pdf.set_text_color(0, 174, 239)
                    pdf.cell(190, 10, "RAUL ROMAO", ln=True, align='C')
                    pdf.set_font("Arial", 'B', 10)
                    pdf.set_text_color(120, 120, 120)
                    pdf.cell(190, 5, "ASSESSORIA ESPORTIVA", ln=True, align='C')
                    pdf.ln(5)
                
                pdf.set_font("Arial", '', 11)
                pdf.set_text_color(50, 50, 50)
                pdf.cell(190, 6, f"Distancia: {dist_nome}  |  Prova: {data_prova.strftime('%d/%m/%Y')} ({semanas_totais} sem.)", ln=True, align='C')
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(190, 6, f"TEMPO ATUAL: {formatar_pace(min_atual*60)}   >>>   TEMPO ALVO: {formatar_pace(min_alvo*60)}", ln=True, align='C')
                pdf.ln(6)
                
                # Tabela de Zonas no PDF (Colorida)
                pdf.set_font("Arial", 'B', 10)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(190, 7, "ZONAS DE TREINAMENTO (RITMOS ALVO):", ln=True)
                
                pdf.set_font("Arial", 'B', 9)
                pdf.set_fill_color(220, 245, 225); pdf.set_text_color(20, 100, 30)
                pdf.cell(45, 7, " Z1 (Regenerativo)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z1}", border=1, fill=True, ln=True)
                pdf.cell(45, 7, " Z2 (Endurance)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z2}", border=1, fill=True, ln=True)
                
                pdf.set_fill_color(255, 245, 200); pdf.set_text_color(150, 100, 0)
                pdf.cell(45, 7, " Z3 (Tempo Run)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z3}", border=1, fill=True, ln=True)
                pdf.cell(45, 7, " Z4 (Limiar)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z4}", border=1, fill=True, ln=True)
                
                pdf.set_fill_color(250, 215, 215); pdf.set_text_color(150, 20, 20)
                pdf.cell(45, 7, " Z5 (VO2 / Tiros)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z5}", border=1, fill=True, ln=True)
                
                pdf.ln(6)
                pdf.set_text_color(0, 0, 0)
                
                # Listagem dos Treinos no PDF (Um embaixo do outro, bem espaçado)
                for sem_info in dados_pdf:
                    pdf.set_font("Arial", 'B', 10)
                    pdf.set_fill_color(230, 230, 230)
                    pdf.cell(190, 8, f" SEMANA {sem_info['semana']} - {sem_info['fase']} | Volume: {sem_info['volume']}km", border=1, ln=True, fill=True)
                    
                    for tr in sem_info['treinos']:
                        pdf.set_font("Arial", 'B', 9)
                        pdf.cell(45, 7, f" {tr['Dia']} ({tr['Treino']}):")
                        pdf.set_font("Arial", '', 9)
                        texto_limpo = tr['Estrutura'].replace("é", "e").replace("á", "a").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ç", "c").replace("ã", "a").replace("õ", "o").replace('"', " seg")
                        pdf.multi_cell(145, 7, f"{texto_limpo}")
                    pdf.ln(3)
                
                pdf.ln(2)
                pdf.set_font("Arial", 'I', 8)
                pdf.set_text_color(120, 120, 120)
                pdf.multi_cell(190, 4, "AVISO: Planilha preditiva baseada na proporcao 80/20. O treinamento seguro exige acompanhamento direto de um Profissional de Educacao Fisica.")
                
                pdf_bytes = bytes(pdf.output())
                
                st.download_button(label="📄 BAIXAR PLANILHA PDF (Raul Romão)", data=pdf_bytes, file_name="RaulRomao_Assessoria.pdf", mime="application/pdf", type="primary", use_container_width=True)
                
                st.markdown("<div class='disclaimer-planilha'><strong>⚠️ AUTO-REGULAÇÃO:</strong> A corrida exige ajustes vivos. Treinar sem respeitar o feedback do corpo leva a lesões. Para um ajuste humanizado, contrate a assessoria.</div>", unsafe_allow_html=True)
                
            except ValueError:
                st.error("Erro numérico. Verifique os tempos.")
        else:
            st.error("🔒 Código VIP incorreto. Tente novamente.")
    else:
        st.warning("⚠️ Marque os dias da semana, o dia do longo e preencha os tempos para o VIP funcionar.")
