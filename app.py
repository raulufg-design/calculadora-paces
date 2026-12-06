import streamlit as st
import pandas as pd
from datetime import date, timedelta
import math
from fpdf import FPDF

st.set_page_config(page_title="Raul Romão - Assessoria", page_icon="🏃", layout="centered")

# CSS Avançado 
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stAppViewContainer"] { background-color: #0d0d0d; color: #ffffff; }
    .titulo { text-align: center; color: #00AEEF; font-family: 'Montserrat', sans-serif; font-weight: 900; margin-bottom: 5px; font-size: 2.2rem;}
    .subtitulo { text-align: center; color: #888; font-family: 'Montserrat', sans-serif; font-size: 0.9rem; margin-bottom: 25px; letter-spacing: 2px; }
    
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
    
    .aviso-box { background-color: rgba(255,255,255,0.05); padding: 12px; border-radius: 6px; font-size: 0.8rem; color: #aaa; margin-bottom: 25px; line-height: 1.4; }
    .disclaimer-planilha { background-color: rgba(255, 170, 0, 0.1); border-left: 4px solid #FFAA00; padding: 15px; border-radius: 5px; margin-top: 20px; font-size: 0.85rem; color: #ffd480; line-height: 1.5; }
    
    [data-testid="stDataFrame"] { width: 100%; }
    .streamlit-expanderHeader { font-weight: bold !important; color: #00AEEF !important; }
    </style>
""", unsafe_allow_html=True)

try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 class='titulo'>RAUL ROMÃO</h2>", unsafe_allow_html=True)
st.markdown("<div class='subtitulo'>ASSESSORIA ESPORTIVA | PERIODIZAÇÃO</div>", unsafe_allow_html=True)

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

def limpa_texto(texto):
    return texto.replace("é","e").replace("á","a").replace("í","i").replace("ó","o").replace("ú","u").replace("ç","c").replace("ã","a").replace("õ","o").replace("ê","e").replace("â","a")

distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "15 km": 15, "21 km": 21.097, "42 km": 42.195}

# ==========================================
# SEÇÃO 1: ÁREA GRATUITA
# ==========================================
st.markdown("### 1️⃣ Diagnóstico de Performance (Seu Nível Atual)")
dist_nome = st.selectbox("Qual foi a distância do seu último teste ou prova?", ["3 km", "5 km", "10 km", "21 km", "42 km"], key="dist_gratis")
tempo_atual = st.text_input("Tempo Realizado (Ex: 5000 para 50:00)", placeholder="Ex: 5000", key="tempo_gratis")

if st.button("CALCULAR DIAGNÓSTICO (GRÁTIS)", type="primary", use_container_width=True):
    if tempo_atual:
        try:
            min_atual = converter_para_minutos(tempo_atual)
            dist_km = distancias[dist_nome]
            pace_sec = (min_atual / dist_km) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[dist_km]
            ref_sec = pace_sec * fator
            
            st.success("Análise fisiológica concluída com sucesso!")
            
            st.subheader("🛡️ Mapeamento de Zonas de Treino (Hoje)")
            tabela_html = f"""
            <table class="evo-table">
                <tr><td class="z-green"><span class="badge bg-green">Z1</span><span class="t-name">Regenerativo</span><span class="t-desc">Intensidade Muito Leve</span></td><td class="t-pace">{formatar_pace(ref_sec + 75)} a {formatar_pace(ref_sec + 105)}</td></tr>
                <tr><td class="z-green"><span class="badge bg-green">Z2</span><span class="t-name">Endurance</span><span class="t-desc">Intensidade Leve</span></td><td class="t-pace">{formatar_pace(ref_sec + 45)} a {formatar_pace(ref_sec + 75)}</td></tr>
                <tr><td class="z-yellow"><span class="badge bg-yellow">Z3</span><span class="t-name">Tempo Run</span><span class="t-desc">Intensidade Moderada</span></td><td class="t-pace">{formatar_pace(ref_sec + 25)} a {formatar_pace(ref_sec + 45)}</td></tr>
                <tr><td class="z-yellow"><span class="badge bg-yellow">Z4</span><span class="t-name">Limiar</span><span class="t-desc">Intensidade Alta</span></td><td class="t-pace">{formatar_pace(ref_sec + 5)} a {formatar_pace(ref_sec + 25)}</td></tr>
                <tr><td class="z-red"><span class="badge bg-red">Z5</span><span class="t-name">VO2 Máx</span><span class="t-desc">Intensidade Muito Alta</span></td><td class="t-pace">{formatar_pace(ref_sec - 15)} a {formatar_pace(ref_sec + 5)}</td></tr>
                <tr><td class="z-red"><span class="badge bg-red">Z6</span><span class="t-name">Velocidade</span><span class="t-desc">Intensidade Crítica</span></td><td class="t-pace">{formatar_pace(ref_sec - 35)} a {formatar_pace(ref_sec - 15)}</td></tr>
            </table>
            """
            st.markdown(tabela_html, unsafe_allow_html=True)
            
            st.subheader("⏱️ Projeção de Performance (Outras Distâncias)")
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
            
            st.markdown("<div class='aviso-box'><strong>⚠️ Atenção:</strong> A corrida é um esporte multifatorial. Estas projeções são ideais e matemáticas. Absorver essas cargas na vida real exige adaptação mecânica e muscular gradual.</div>", unsafe_allow_html=True)
        except ValueError:
            st.error("Digite um tempo válido.")

# ==========================================
# SEÇÃO 2: ÁREA VIP (OBJETIVO ESPECÍFICO)
# ==========================================
st.markdown("---")
st.markdown("### 🚀 2️⃣ Planejamento Específico (Prova Alvo)")
st.write("Configure sua rotina para gerar e baixar a planilha científica em PDF.")

c_nome, c_exp = st.columns(2)
with c_nome:
    nome_aluno = st.text_input("Nome Completo", placeholder="Ex: João da Silva")
with c_exp:
    experiencia = st.selectbox("Nível de Experiência", ["Iniciante (Foco em Concluir)", "Intermediário (Melhorar Tempo)", "Avançado (Alta Performance)"])

c1, c2 = st.columns(2)
with c1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado", placeholder="Ex: 4500", key="t_alvo")
    volume_sem = st.number_input("Volume Atual (km/sem)", min_value=15, max_value=120, value=30, step=5)
with c2:
    data_prova = st.date_input("Data da Prova Alvo", min_value=date.today() + timedelta(days=7))

# Sistema de Recomendação de Dias
if dist_nome in ["3 km", "5 km", "10 km"]:
    sugestao_dias = "3 a 4 dias"
elif dist_nome == "15 km" or dist_nome == "21 km":
    sugestao_dias = "4 a 5 dias"
else: # 42km
    sugestao_dias = "5 a 6 dias" if "Avançado" in experiencia else "4 a 5 dias"

st.info(f"💡 **Recomendação Evolution:** Para a prova de {dist_nome} no nível {experiencia.split(' ')[0]}, recomendamos treinar **{sugestao_dias} na semana** para blindar o corpo contra lesões.")

st.write("**Dias e Frequência de Treino:**")
dias_semana_opcoes = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
dias_selecionados = st.multiselect("Marque os dias que você vai treinar na semana:", dias_semana_opcoes, default=["Terça", "Quinta", "Sábado"])

dia_longo = None
if dias_selecionados:
    dia_longo = st.selectbox("Qual desses dias será o Treino Longo?", dias_selecionados, index=len(dias_selecionados)-1)

st.markdown("<hr style='border-top: 1px dashed #333; margin: 25px 0px;'>", unsafe_allow_html=True)
senha_vip = st.text_input("🔑 Código VIP", type="password", placeholder="Insira o código da assessoria")
wpp_venda = "https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Quero%20comprar%20um%20Código%20VIP%20para%20minha%20planilha."
st.markdown(f"<a href='{wpp_venda}' target='_blank' class='link-comprar'>Não tem um código? Clique aqui para comprar.</a>", unsafe_allow_html=True)

texto_aviso_lesao = """
<strong>⚠️ AVISO: LASTRO FISIOLÓGICO E PREVENÇÃO DE LESÕES</strong><br>
A corrida de performance é multifatorial. O volume e os estímulos matemáticos propostos precisam ser avaliados contra o seu <strong>lastro fisiológico</strong> (tempo de experiência). Aumentos bruscos de carga elevam drasticamente o risco de lesões.<br><br>
Para que seu corpo absorva os treinos com segurança, é indispensável o acompanhamento de uma <strong>equipe multidisciplinar</strong> (Profissional de Educação Física e Fisioterapeuta).
"""

if st.button("GERAR PERIODIZAÇÃO COMPLETA (VIP)", type="secondary", use_container_width=True):
    if nome_aluno and tempo_atual and tempo_alvo and dias_selecionados and dia_longo:
        if senha_vip.upper() in codigos_validos:
            try:
                min_atual = converter_para_minutos(tempo_atual)
                min_alvo = converter_para_minutos(tempo_alvo)
                dist_km = distancias[dist_nome]
                pace_alvo_sec = (min_alvo / dist_km) * 60
                fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[dist_km]
                ref_alvo = pace_alvo_sec * fator
                
                # ZONAS ALVO (Com gap de 20 a 30 seg, baseadas na prova alvo)
                p_Z1 = f"{formatar_pace(ref_alvo + 75)} a {formatar_pace(ref_alvo + 105)}" 
                p_Z2 = f"{formatar_pace(ref_alvo + 45)} a {formatar_pace(ref_alvo + 75)}"
                p_Z3 = f"{formatar_pace(ref_alvo + 25)} a {formatar_pace(ref_alvo + 45)}"
                p_Z4 = f"{formatar_pace(ref_alvo + 5)} a {formatar_pace(ref_alvo + 25)}"
                p_Z5 = f"{formatar_pace(ref_alvo - 15)} a {formatar_pace(ref_alvo + 5)}"
                p_Z6 = f"{formatar_pace(ref_alvo - 35)} a {formatar_pace(ref_alvo - 15)}"
                
                dias_restantes = (data_prova - date.today()).days
                semanas_totais = math.ceil(dias_restantes / 7)
                
                st.success(f"Projeto VIP liberado para {nome_aluno}! Faltam {semanas_totais} semanas.")
                
                st.divider()
                st.subheader("📅 Periodização Científica (Ondulatória 3:1)")
                
                dias_ordenados = sorted(dias_selecionados, key=lambda x: dias_semana_ordem[x])
                outros_dias = [d for d in dias_ordenados if d != dia_longo]
                is_long_dist = dist_nome in ["15 km", "21 km", "42 km"]
                
                ciclo_exibicao = min(semanas_totais, 20) 
                dados_pdf = []
                
                for sem in range(1, ciclo_exibicao + 1):
                    semanas_faltando = ciclo_exibicao - sem
                    
                    posicao_ciclo = (sem - 1) % 4
                    if posicao_ciclo == 0: mult_vol = 1.05
                    elif posicao_ciclo == 1: mult_vol = 1.10
                    elif posicao_ciclo == 2: mult_vol = 1.15
                    else: mult_vol = 0.90 # Semana de choque/recuperação
                    
                    if semanas_faltando <= 1:
                        fase = "Polimento (Tapering)"
                        v_sem = round(volume_sem * (0.4 if semanas_faltando == 0 else 0.65))
                        treino_forte_info = {"tipo": "Limiar", "dist_km": 4, "desc": f"Ativação Limiar: 3km Z4 ({p_Z4}) + 4x 200m Z6"}
                    elif sem <= (ciclo_exibicao * 0.4):
                        fase = "Base Aeróbica"
                        v_sem = round(volume_sem * mult_vol)
                        if sem % 2 == 0:
                            treino_forte_info = {"tipo": "Fartlek", "dist_km": 4, "desc": f"Fartlek: 2km Forte (Z4) / 2km Leve (Z2)"}
                        else:
                            # 10x 100m = 2km ida e volta
                            treino_forte_info = {"tipo": "Rampa", "dist_km": 2, "desc": f"Treino de Rampa: 10x 100m subida forte c/ descida leve"}
                    else:
                        fase = "Fase Específica"
                        mult_vol_especifico = mult_vol + 0.10 if posicao_ciclo != 3 else 1.00
                        v_sem = round(volume_sem * mult_vol_especifico) 
                        
                        if not is_long_dist:
                            if sem % 2 == 0:
                                # 12x 200m = 2.4km (Arredondado para 2.5)
                                treino_forte_info = {"tipo": "Tiros Curtos", "dist_km": 2.5, "desc": f"Tiros Curtos: 12x 200m ({p_Z6}) c/ 45\" rec"}
                            else:
                                # 8x 400m = 3.2km
                                treino_forte_info = {"tipo": "Tiros Médios", "dist_km": 3.2, "desc": f"Tiros Médios: 8x 400m ({p_Z5}) c/ 1' rec"}
                        else:
                            if sem % 3 == 0:
                                # 3x 2000m = 6km
                                treino_forte_info = {"tipo": "Limiar Longo", "dist_km": 6, "desc": f"Limiar Fracionado: 3x 2000m ({p_Z4}) c/ 3' rec"}
                            elif sem % 3 == 1:
                                # Tempo run contínuo 6km
                                treino_forte_info = {"tipo": "Tempo Run", "dist_km": 6, "desc": f"Tempo Run: 6km contínuos em Limiar ({p_Z4})"}
                            else:
                                # 5x 1000m = 5km
                                treino_forte_info = {"tipo": "Tiros Longos", "dist_km": 5, "desc": f"Tiros Longos: 5x 1000m ({p_Z5}) c/ 2' rec"}
                                
                        if semanas_faltando == 3:
                            treino_forte_info = {"tipo": "Tiros Longos", "dist_km": 4, "desc": f"Tiros Longos: 4x 1000m ({p_Z4}) c/ 3' rec"}
                    
                    tabela = []
                    vol_longo = max(4, round(v_sem * 0.35))
                    
                    if "Iniciante" in experiencia and vol_longo > (v_sem * 0.45):
                        vol_longo = math.floor(v_sem * 0.45)
                        
                    vol_restante = v_sem - vol_longo
                    
                    if fase == "Fase Específica" and vol_longo >= 14 and "Iniciante" not in experiencia:
                        bloco_limiar = math.floor(vol_longo * 0.6)
                        desaq_longo = max(1, math.floor(vol_longo * 0.1))
                        aq_longo = vol_longo - bloco_limiar - desaq_longo
                        estr_longo = f"Longo c/ Estímulo: {aq_longo}km Aq (Z1) + {bloco_limiar}km Bloco Limiar ({p_Z4}) + {desaq_longo}km Desaq (Z1)"
                    else:
                        estr_longo = f"Treino Longo de Endurance: Rodagem Contínua ({p_Z2})"

                    # Separando dia forte e dia de qualidade extra
                    dia_forte = outros_dias[0] if len(outros_dias) > 0 else None
                    dia_qualidade_2 = outros_dias[2] if len(outros_dias) > 2 else None # Se treina 5+ vezes na semana, adiciona 2º dia forte

                    vol_forte = max(4, round(v_sem * 0.20))
                    
                    for dia in dias_ordenados:
                        if dia == dia_longo:
                            tabela.append({"Dia": dia, "Treino": f"{vol_longo}km", "Estrutura": estr_longo})
                            
                        elif dia == dia_forte:
                            # MATEMÁTICA À PROVA DE FALHAS: (Vol Forte) = Aq + Específico + Desaq
                            vol_especifico = math.ceil(treino_forte_info['dist_km'])
                            desaq_f = 1
                            aq_f = max(1, vol_forte - vol_especifico - desaq_f) # Joga o resto pro Aquecimento
                            
                            tabela.append({"Dia": dia, "Treino": f"{vol_forte}km", "Estrutura": f"{aq_f}km Aq (Z1) + {treino_forte_info['desc']} + {desaq_f}km Desaq (Z1)"})
                            
                        elif dia == dia_qualidade_2:
                            # 2º Treino de Qualidade para avançados/frequentes
                            vol_qual_2 = max(3, round(v_sem * 0.15))
                            aq_q2 = max(1, vol_qual_2 - 3)
                            tabela.append({"Dia": dia, "Treino": f"{vol_qual_2}km", "Estrutura": f"{aq_q2}km Aq (Z1) + Tiros: 10x 200m ({p_Z6}) c/ 45\" rec + 1km Desaq (Z1)"})
                            
                        else:
                            # Distribuindo os dias leves
                            qtd_dias_leves = len(outros_dias) - (1 if dia_forte else 0) - (1 if dia_qualidade_2 else 0)
                            vol_disponivel_leve = v_sem - vol_longo - vol_forte - (vol_qual_2 if dia_qualidade_2 else 0)
                            
                            vol_leve_dia = max(2, round(vol_disponivel_leve / max(1, qtd_dias_leves)))
                            tabela.append({"Dia": dia, "Treino": f"{vol_leve_dia}km", "Estrutura": f"Treino Leve: Rodagem Contínua ({p_Z2})"})
                    
                    tabela = sorted(tabela, key=lambda x: dias_semana_ordem.get(x["Dia"], 99))
                    dados_pdf.append({"semana": sem, "fase": fase, "volume": v_sem, "treinos": tabela})
                    
                    with st.expander(f"Semana {sem} - {fase} | Volume: {v_sem} km"):
                        st.dataframe(pd.DataFrame(tabela), hide_index=True)

                # ==========================================
                # GERAÇÃO DO PDF - IDENTIDADE VISUAL RAUL ROMÃO
                # ==========================================
                st.markdown("<hr style='border-top: 1px dashed #333; margin: 30px 0px;'>", unsafe_allow_html=True)
                st.subheader("📥 Download da Planilha Oficial")
                
                pdf = FPDF()
                pdf.add_page()
                
                # FAIXA PRETA E LOGO
                pdf.set_fill_color(13, 13, 13)
                pdf.rect(0, 0, 210, 45, 'F')
                
                try:
                    pdf.image("RAUL ROMÃO PNG 2.png", x=35, y=5, w=140)
                    pdf.ln(45)
                except:
                    pdf.set_font("Arial", 'B', 24)
                    pdf.set_text_color(0, 174, 239)
                    pdf.cell(0, 15, "RAUL ROMAO - ASSESSORIA ESPORTIVA", ln=True, align='C')
                    pdf.ln(10)
                
                # DADOS DO ATLETA (CAIXA DESTAQUE)
                pdf.set_font("Arial", 'B', 12)
                pdf.set_text_color(0, 174, 239)
                pdf.cell(0, 8, "DADOS DO ATLETA E PREPARACAO:", ln=True, align='L')
                
                pdf.set_font("Arial", 'B', 10)
                pdf.set_text_color(40, 40, 40)
                info_atleta = f" Atleta: {limpa_texto(nome_aluno)} | Nivel: {limpa_texto(experiencia.split(' ')[0])}\n"
                info_atleta += f" Prova Alvo: {dist_nome}  |  Data: {data_prova.strftime('%d/%m/%Y')} ({semanas_totais} semanas)\n"
                info_atleta += f" Tempo Atual: {tempo_atual}  >>>  Tempo Alvo: {tempo_alvo}"
                pdf.multi_cell(0, 7, info_atleta, border=1, align='L')
                pdf.ln(5)
                
                # ZONAS DE TREINAMENTO COLORIDAS (COM Z6)
                pdf.set_font("Arial", 'B', 11)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(0, 8, "ZONAS DE TREINAMENTO (RITMOS ALVO):", ln=True, align='L')
                
                pdf.set_font("Arial", 'B', 9)
                
                # Linha 1: Z1 e Z2
                pdf.set_fill_color(220, 245, 225); pdf.set_text_color(20, 100, 30)
                pdf.cell(45, 7, " Z1 (Regenerativo/Aq)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z1}", border=1, fill=True)
                pdf.cell(45, 7, " Z2 (Endurance/Leve)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z2}", border=1, fill=True, ln=True)
                
                # Linha 2: Z3 e Z4
                pdf.set_fill_color(255, 245, 200); pdf.set_text_color(150, 100, 0)
                pdf.cell(45, 7, " Z3 (Tempo Run)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z3}", border=1, fill=True)
                pdf.cell(45, 7, " Z4 (Limiar)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z4}", border=1, fill=True, ln=True)
                
                # Linha 3: Z5 e Z6
                pdf.set_fill_color(250, 215, 215); pdf.set_text_color(150, 20, 20)
                pdf.cell(45, 7, " Z5 (VO2 Máx)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z5}", border=1, fill=True)
                pdf.cell(45, 7, " Z6 (Velocidade)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z6}", border=1, fill=True, ln=True)
                
                pdf.ln(8)
                
                # LISTAGEM DOS TREINOS (Correção de alinhamento esquerdo linha a linha)
                for sem_info in dados_pdf:
                    pdf.set_font("Arial", 'B', 11)
                    pdf.set_fill_color(50, 50, 50)
                    pdf.set_text_color(255, 255, 255)
                    # Cabeçalho da Semana
                    pdf.cell(0, 8, f" SEMANA {sem_info['semana']} - {sem_info['fase']} | Volume da Semana: {sem_info['volume']}km", ln=True, fill=True, align='L')
                    
                    pdf.set_text_color(0, 0, 0)
                    for tr in sem_info['treinos']:
                        # Construindo o bloco do dia separadamente para não bugar o fpdf
                        pdf.set_font("Arial", 'B', 10)
                        pdf.set_fill_color(245, 245, 245)
                        # Primeira linha: Dia e Volume
                        pdf.cell(0, 7, f" {tr['Dia']} | Vol: {tr['Treino']}", ln=True, fill=True, border='LTR', align='L')
                        
                        # Segunda linha: Texto do treino
                        pdf.set_font("Arial", '', 10)
                        texto_limpo = limpa_texto(tr['Estrutura']).replace('"', " seg")
                        pdf.cell(0, 7, f" {texto_limpo}", ln=True, border='LBR', align='L')
                        
                    pdf.ln(4)
                
                pdf.ln(2)
                pdf.set_font("Arial", 'B', 8)
                pdf.set_text_color(200, 30, 30)
                pdf.multi_cell(0, 5, "AVISO DE RISCO: A corrida exige LASTRO FISIOLOGICO. Aumentos bruscos de carga e intensidade elevam o risco de lesoes. O acompanhamento de uma equipe multidisciplinar e fundamental para absorver essa planilha com seguranca.")
                
                pdf_bytes = bytes(pdf.output())
                
                st.download_button(label="📄 BAIXAR PLANILHA PDF OFICIAL", data=pdf_bytes, file_name="RaulRomao_Assessoria.pdf", mime="application/pdf", type="secondary", use_container_width=True)
                
                st.markdown(f"<div class='disclaimer-planilha'>{texto_aviso_lesao}</div>", unsafe_allow_html=True)
                
                st.markdown(f"[💬 Iniciar Acompanhamento Humanizado na Evolution Run](https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Gerei%20minha%20periodização%20VIP.%20Gostaria%20de%20iniciar%20a%20assessoria%20com%20vocês%20para%20treinar%20com%20segurança.)")
                
            except ValueError:
                st.error("Erro numérico. Verifique os tempos (Ex: 5000 para 50:00).")
        else:
            st.error("🔒 Código VIP incorreto. Tente novamente.")
    else:
        st.warning("⚠️ Preencha Nome Completo, Nível de Experiência e Tempos para o VIP funcionar.")
