import streamlit as st
import pandas as pd
from datetime import date, timedelta
import math
from fpdf import FPDF

st.set_page_config(page_title="Raul Romão - Assessoria", page_icon="🏃", layout="centered")

# CSS Avançado e Botão VIP Dourado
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
    trocas = {
        "é": "e", "á": "a", "í": "i", "ó": "o", "ú": "u",
        "ç": "c", "ã": "a", "õ": "o", "ê": "e", "â": "a",
        "ô": "o", "É": "E", "Á": "A", "Í": "I", "Ó": "O",
        "Ú": "U", "Ç": "C", "Ã": "A", "Õ": "O", "Ê": "E",
        "Â": "A", "Ô": "O", "–": "-", "—": "-"
    }
    for k, v in trocas.items():
        texto = texto.replace(k, v)
    return texto.encode("latin-1", "replace").decode("latin-1")

def obter_recomendacao_dias(dist_nome, experiencia):
    if dist_nome in ["3 km", "5 km", "10 km"]:
        if "Iniciante" in experiencia:
            return "3 dias/semana (base sólida e recuperação articular; referência de volume ~20–35 km/sem)"
        elif "Intermediário" in experiencia:
            return "3 a 4 dias/semana (bom equilíbrio entre estímulo de velocidade e recuperação; referência ~35–55 km/sem)"
        else:
            return "4 a 5 dias/semana (maior frequência para sustentar estímulos de VO2/ritmo sem sobrecarga isolada; referência ~55–80+ km/sem)"
    elif dist_nome in ["15 km", "21 km"]:
        if "Iniciante" in experiencia:
            return "3 a 4 dias/semana (foco em concluir com segurança e progressão gradual do longo; referência ~25–45 km/sem)"
        elif "Intermediário" in experiencia:
            return "4 a 5 dias/semana (melhor distribuição de limiar e longos; referência ~45–70 km/sem)"
        else:
            return "5 a 6 dias/semana (sustentação de volume e ritmo de prova; referência ~70–95+ km/sem)"
    else:  # 42 km
        if "Iniciante" in experiencia:
            return "4 dias/semana (prioridade absoluta em concluir com margem de segurança; referência ~35–55 km/sem)"
        elif "Intermediário" in experiencia:
            return "4 a 5 dias/semana (suporte ao volume de longos e blocos de ritmo; referência ~55–80 km/sem)"
        else:
            return "5 a 6 dias/semana (essencial para metas de performance alta, como buscar sub-3h com volume elevado; referência ~80–110+ km/sem)"

def semanas_polimento_por_distancia(dist_nome):
    if dist_nome in ["3 km", "5 km", "10 km", "15 km"]:
        return 2
    elif dist_nome == "21 km":
        return 3
    else:  # 42 km
        return 4

distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "15 km": 15, "21 km": 21.097, "42 km": 42.195}

# ==========================================
# SEÇÃO 1: ÁREA GRATUITA
# ==========================================
st.markdown("### 1️⃣ Diagnóstico de Performance (Seu Nível Atual)")
dist_nome = st.selectbox("Qual foi a distância do seu último teste ou prova?", ["3 km", "5 km", "10 km", "15 km", "21 km", "42 km"], key="dist_gratis")
tempo_atual = st.text_input("Tempo Realizado (Ex: 5000 para 50:00)", placeholder="Ex: 5000", key="tempo_gratis")

if st.button("CALCULAR DIAGNÓSTICO (GRÁTIS)", type="primary", use_container_width=True):
    if tempo_atual:
        try:
            min_atual = converter_para_minutos(tempo_atual)
            dist_km = distancias[dist_nome]
            pace_sec = (min_atual / dist_km) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 15: 0.90, 21.097: 0.88, 42.195: 0.84}[dist_km]
            ref_sec = pace_sec * fator
            
            st.success("Análise fisiológica concluída com sucesso!")
            
            st.subheader("🛡️ Mapeamento de Zonas de Treino (Hoje)")
            tabela_html = f"""
            <table class="evo-table">
                <tr><td class="z-green"><span class="badge bg-green">Z1</span><span class="t-name">Regenerativo/Aq</span><span class="t-desc">Intensidade Muito Leve</span></td><td class="t-pace">{formatar_pace(ref_sec + 70)} a {formatar_pace(ref_sec + 90)}</td></tr>
                <tr><td class="z-green"><span class="badge bg-green">Z2</span><span class="t-name">Endurance/Leve</span><span class="t-desc">Intensidade Leve</span></td><td class="t-pace">{formatar_pace(ref_sec + 45)} a {formatar_pace(ref_sec + 65)}</td></tr>
                <tr><td class="z-yellow"><span class="badge bg-yellow">Z3</span><span class="t-name">Tempo Run</span><span class="t-desc">Intensidade Moderada</span></td><td class="t-pace">{formatar_pace(ref_sec + 25)} a {formatar_pace(ref_sec + 45)}</td></tr>
                <tr><td class="z-yellow"><span class="badge bg-yellow">Z4</span><span class="t-name">Limiar</span><span class="t-desc">Intensidade Alta</span></td><td class="t-pace">{formatar_pace(ref_sec + 5)} a {formatar_pace(ref_sec + 25)}</td></tr>
                <tr><td class="z-red"><span class="badge bg-red">Z5</span><span class="t-name">VO2/Tiros</span><span class="t-desc">Intensidade Muito Alta</span></td><td class="t-pace">{formatar_pace(ref_sec - 15)} a {formatar_pace(ref_sec + 5)}</td></tr>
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
    volume_sem = st.number_input("Volume Atual (km/sem)", min_value=15, max_value=150, value=30, step=5)
with c2:
    data_prova = st.date_input("Data da Prova Alvo", min_value=date.today() + timedelta(days=7))
    dias_atuais = st.selectbox("Dias de treino ATUAIS/sem", [2, 3, 4, 5, 6, 7], index=2)

# Recomendação completa para todas as distâncias e níveis
sugestao_dias = obter_recomendacao_dias(dist_nome, experiencia)
sem_polimento = semanas_polimento_por_distancia(dist_nome)
st.info(f"💡 **Recomendação Evolution ({dist_nome} | {experiencia.split(' ')[0]}):** {sugestao_dias}. Polimento programado: **{sem_polimento} semana(s)** antes da prova.")

st.write("**Seleção de Rotina:**")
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
<strong>⚠️ AVISO DE RISCO: LASTRO FISIOLÓGICO</strong><br>
A corrida de performance é multifatorial. O volume proposto precisa ser avaliado contra o seu tempo de experiência e lastro fisiológico. Aumentos bruscos elevam drasticamente o risco de lesões articulares e tendíneas.<br><br>
Para que seu corpo absorva os treinos com segurança, é indispensável o acompanhamento de uma <strong>equipe multidisciplinar</strong> (Profissional de Educação Física e Fisioterapeuta). Treinar sem regulação de fadiga é perigoso.
"""

if st.button("GERAR PERIODIZAÇÃO COMPLETA (VIP)", type="secondary", use_container_width=True):
    if nome_aluno and tempo_atual and tempo_alvo and dias_selecionados and dia_longo:
        if senha_vip.upper() in codigos_validos:
            try:
                min_atual = converter_para_minutos(tempo_atual)
                min_alvo = converter_para_minutos(tempo_alvo)
                dist_km = distancias[dist_nome]
                pace_alvo_sec = (min_alvo / dist_km) * 60
                fator = {3: 1.06, 5: 1.0, 10: 0.93, 15: 0.90, 21.097: 0.88, 42.195: 0.84}[dist_km]
                ref_alvo = pace_alvo_sec * fator
                
                # ZONAS ALVO COM GAP DE 20 SEGUNDOS (CRAVADAS) E COM Z6
                p_Z1 = f"{formatar_pace(ref_alvo + 70)} a {formatar_pace(ref_alvo + 90)}" 
                p_Z2 = f"{formatar_pace(ref_alvo + 45)} a {formatar_pace(ref_alvo + 65)}"
                p_Z3 = f"{formatar_pace(ref_alvo + 25)} a {formatar_pace(ref_alvo + 45)}"
                p_Z4 = f"{formatar_pace(ref_alvo + 5)} a {formatar_pace(ref_alvo + 25)}"
                p_Z5 = f"{formatar_pace(ref_alvo - 15)} a {formatar_pace(ref_alvo + 5)}"
                p_Z6 = f"{formatar_pace(ref_alvo - 35)} a {formatar_pace(ref_alvo - 15)}"
                
                dias_restantes = (data_prova - date.today()).days
                semanas_totais = max(1, math.ceil(dias_restantes / 7))
                
                st.success(f"Projeto VIP liberado para {nome_aluno}! Faltam {semanas_totais} semanas.")
                
                st.divider()
                st.subheader("📅 Periodização Científica (Ondulatória 3:1 + Polimento)")
                
                dias_ordenados = sorted(dias_selecionados, key=lambda x: dias_semana_ordem[x])
                outros_dias = [d for d in dias_ordenados if d != dia_longo]
                is_long_dist = dist_nome in ["15 km", "21 km", "42 km"]
                
                polimento_semanas = semanas_polimento_por_distancia(dist_nome)
                ciclo_exibicao = min(semanas_totais, 24)
                dados_pdf = []
                
                for sem in range(1, ciclo_exibicao + 1):
                    semanas_faltando = ciclo_exibicao - sem  # 0 na semana da prova, 1 na anterior...
                    
                    posicao_ciclo = (sem - 1) % 4
                    if posicao_ciclo == 0: mult_vol = 1.05
                    elif posicao_ciclo == 1: mult_vol = 1.10
                    elif posicao_ciclo == 2: mult_vol = 1.15
                    else: mult_vol = 0.90  # Semana regenerativa 3:1
                    
                    # DEFINIÇÃO DE FASE: POLIMENTO (2, 3 ou 4 semanas), BASE E ESPECÍFICA
                    if semanas_faltando < polimento_semanas:
                        fase = "Polimento (Tapering)"
                        # Redução progressiva até a semana da prova
                        passo_pol = polimento_semanas - semanas_faltando
                        fatores_pol = {1: 0.70, 2: 0.55, 3: 0.45, 4: 0.35}
                        f_pol = fatores_pol.get(passo_pol, 0.45)
                        v_sem = max(10, round(volume_sem * f_pol))
                        treino_forte_info = {
                            "dist_parte": 3,
                            "desc_parte": f"3km Ritmo Limiar ({p_Z4}) + 4x 200m Velocidade ({p_Z6}) c/ 1' rec"
                        }
                    elif sem <= max(1, math.floor((ciclo_exibicao - polimento_semanas) * 0.45)):
                        fase = "Base Aeróbica"
                        v_sem = round(volume_sem * mult_vol)
                        if sem % 2 == 0:
                            treino_forte_info = {
                                "dist_parte": 4,
                                "desc_parte": f"Fartlek: 4km alternando 1km Forte ({p_Z4}) / 1km Leve ({p_Z2})"
                            }
                        else:
                            treino_forte_info = {
                                "dist_parte": 2,
                                "desc_parte": f"Rampa: 10x 100m subida forte c/ descida leve"
                            }
                    else:
                        fase = "Fase Específica"
                        mult_vol_especifico = mult_vol + 0.10 if posicao_ciclo != 3 else 1.00
                        v_sem = round(volume_sem * mult_vol_especifico)
                        
                        if not is_long_dist:
                            if sem % 3 == 0:
                                treino_forte_info = {
                                    "dist_parte": 3,
                                    "desc_parte": f"Tiros 200m: 12x 200m ({p_Z6}) c/ 45\" rec"
                                }
                            elif sem % 3 == 1:
                                treino_forte_info = {
                                    "dist_parte": 4,
                                    "desc_parte": f"Tiros 400m: 8x 400m ({p_Z5}) c/ 1' rec"
                                }
                            else:
                                treino_forte_info = {
                                    "dist_parte": 4,
                                    "desc_parte": f"Limiar: 4km em Ritmo de Limiar ({p_Z4})"
                                }
                        else:
                            if sem % 3 == 0:
                                treino_forte_info = {
                                    "dist_parte": 6,
                                    "desc_parte": f"Limiar: 3x 2000m ({p_Z4}) c/ 2'30\" rec"
                                }
                            elif sem % 3 == 1:
                                treino_forte_info = {
                                    "dist_parte": 6,
                                    "desc_parte": f"Limiar Contínuo: 6km ({p_Z4})"
                                }
                            else:
                                treino_forte_info = {
                                    "dist_parte": 5,
                                    "desc_parte": f"Tiros 1000m: 5x 1000m ({p_Z5}) c/ 2' rec"
                                }
                    
                    tabela = []
                    vol_longo = max(4, round(v_sem * 0.35))
                    if "Iniciante" in experiencia and vol_longo > (v_sem * 0.45):
                        vol_longo = max(4, math.floor(v_sem * 0.45))
                    if vol_longo >= v_sem and len(dias_ordenados) > 1:
                        vol_longo = max(4, v_sem - (len(dias_ordenados) - 1) * 3)
                        
                    vol_restante = max(0, v_sem - vol_longo)
                    
                    # Estrutura do Treino Longo (com aquecimento, parte principal e desaquecimento)
                    if fase == "Fase Específica" and vol_longo >= 12 and "Iniciante" not in experiencia:
                        aq_longo = 2
                        desaq_longo = 2
                        bloco_limiar = max(2, vol_longo - aq_longo - desaq_longo)
                        estr_longo = f"Longo ({vol_longo}km): {aq_longo}km Aq ({p_Z1}) + {bloco_limiar}km Bloco ({p_Z4}) + {desaq_longo}km Desaq ({p_Z1})"
                    else:
                        aq_longo = 2 if vol_longo >= 8 else 1
                        desaq_longo = 1 if vol_longo >= 6 else 1
                        miolo_longo = max(1, vol_longo - aq_longo - desaq_longo)
                        estr_longo = f"Longo ({vol_longo}km): {aq_longo}km Aq ({p_Z1}) + {miolo_longo}km ({p_Z2}) + {desaq_longo}km Desaq ({p_Z1})"

                    dia_forte = outros_dias[0] if len(outros_dias) > 0 else None
                    dia_qualidade_2 = outros_dias[2] if len(outros_dias) > 2 else None

                    vol_forte = max(4, round(v_sem * 0.20)) if dia_forte else 0
                    vol_qual_2 = max(4, round(v_sem * 0.15)) if dia_qualidade_2 else 0

                    for dia in dias_ordenados:
                        if dia == dia_longo:
                            tabela.append({"Dia": dia, "Treino": f"{vol_longo}km", "Estrutura": estr_longo})
                            
                        elif dia == dia_forte:
                            desaq_f = 1
                            parte_esp = min(treino_forte_info["dist_parte"], max(1, vol_forte - 2))
                            aq_f = max(1, vol_forte - parte_esp - desaq_f)
                            vol_dia_real = aq_f + parte_esp + desaq_f
                            tabela.append({
                                "Dia": dia,
                                "Treino": f"{vol_dia_real}km",
                                "Estrutura": f"{aq_f}km Aq ({p_Z1}) + {treino_forte_info['desc_parte']} + {desaq_f}km Desaq ({p_Z1})"
                            })
                            
                        elif dia == dia_qualidade_2:
                            desaq_q2 = 1
                            parte_q2 = min(3, max(1, vol_qual_2 - 2))
                            aq_q2 = max(1, vol_qual_2 - parte_q2 - desaq_q2)
                            vol_dia_q2 = aq_q2 + parte_q2 + desaq_q2
                            tabela.append({
                                "Dia": dia,
                                "Treino": f"{vol_dia_q2}km",
                                "Estrutura": f"{aq_q2}km Aq ({p_Z1}) + Tiros 200m: 10x 200m ({p_Z6}) c/ 45\" rec + {desaq_q2}km Desaq ({p_Z1})"
                            })
                            
                        else:
                            qtd_dias_leves = max(1, len(outros_dias) - (1 if dia_forte else 0) - (1 if dia_qualidade_2 else 0))
                            vol_disponivel_leve = max(2 * qtd_dias_leves, v_sem - vol_longo - vol_forte - vol_qual_2)
                            vol_leve_dia = max(2, round(vol_disponivel_leve / qtd_dias_leves))
                            tabela.append({
                                "Dia": dia,
                                "Treino": f"{vol_leve_dia}km",
                                "Estrutura": f"Rodagem Contínua Leve ({p_Z2})"
                            })
                    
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
                pdf.set_auto_page_break(auto=True, margin=12)
                pdf.add_page()
                
                # FAIXA PRETA E LOGO
                pdf.set_fill_color(13, 13, 13)
                pdf.rect(0, 0, 210, 45, 'F')
                
                try:
                    pdf.image("RAUL ROMÃO PNG 2.png", x=35, y=5, w=140)
                    pdf.ln(45)
                except:
                    pdf.set_x(pdf.l_margin)
                    pdf.set_font("Arial", 'B', 20)
                    pdf.set_text_color(0, 174, 239)
                    pdf.cell(0, 12, "RAUL ROMAO ASSESSORIA ESPORTIVA", ln=True, align='C')
                    pdf.ln(8)
                
                # DADOS DO ATLETA (CAIXA DESTAQUE ALINHADA À ESQUERDA)
                pdf.set_x(pdf.l_margin)
                pdf.set_font("Arial", 'B', 12)
                pdf.set_text_color(0, 174, 239)
                pdf.cell(0, 8, "DADOS DO ATLETA E PREPARACAO:", ln=True, align='L')
                
                pdf.set_x(pdf.l_margin)
                pdf.set_font("Arial", 'B', 10)
                pdf.set_text_color(40, 40, 40)
                info_atleta = (
                    f"Atleta: {limpa_texto(nome_aluno)} | Nivel: {limpa_texto(experiencia.split(' ')[0])}\n"
                    f"Prova Alvo: {limpa_texto(dist_nome)} | Data: {data_prova.strftime('%d/%m/%Y')} ({semanas_totais} sem. | Polimento: {polimento_semanas} sem.)\n"
                    f"Tempo Atual: {limpa_texto(tempo_atual)}  >>>  Tempo Alvo: {limpa_texto(tempo_alvo)}"
                )
                pdf.multi_cell(0, 6.5, info_atleta, border=1, align='L')
                pdf.ln(5)
                
                # ZONAS DE TREINAMENTO COLORIDAS (COM Z6)
                pdf.set_x(pdf.l_margin)
                pdf.set_font("Arial", 'B', 11)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(0, 8, "ZONAS DE TREINAMENTO (RITMOS ALVO):", ln=True, align='L')
                
                pdf.set_font("Arial", 'B', 9)
                
                pdf.set_x(pdf.l_margin)
                pdf.set_fill_color(220, 245, 225); pdf.set_text_color(20, 100, 30)
                pdf.cell(45, 7, " Z1 (Regenerativo/Aq)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z1}", border=1, fill=True)
                pdf.cell(45, 7, " Z2 (Endurance/Leve)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z2}", border=1, fill=True, ln=True)
                
                pdf.set_x(pdf.l_margin)
                pdf.set_fill_color(255, 245, 200); pdf.set_text_color(150, 100, 0)
                pdf.cell(45, 7, " Z3 (Tempo Run)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z3}", border=1, fill=True)
                pdf.cell(45, 7, " Z4 (Limiar)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z4}", border=1, fill=True, ln=True)
                
                pdf.set_x(pdf.l_margin)
                pdf.set_fill_color(250, 215, 215); pdf.set_text_color(150, 20, 20)
                pdf.cell(45, 7, " Z5 (VO2 Max)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z5}", border=1, fill=True)
                pdf.cell(45, 7, " Z6 (Velocidade)", border=1, fill=True)
                pdf.cell(50, 7, f" {p_Z6}", border=1, fill=True, ln=True)
                
                pdf.ln(8)
                
                # LISTAGEM DOS TREINOS (SEMPRE RESETANDO X PARA A MARGEM ESQUERDA)
                for sem_info in dados_pdf:
                    pdf.set_x(pdf.l_margin)
                    pdf.set_font("Arial", 'B', 10.5)
                    pdf.set_fill_color(45, 45, 45)
                    pdf.set_text_color(255, 255, 255)
                    cab_sem = limpa_texto(f" SEMANA {sem_info['semana']} - {sem_info['fase']} | Volume: {sem_info['volume']}km")
                    pdf.cell(0, 7.5, cab_sem, ln=True, fill=True, align='L')
                    
                    pdf.set_text_color(0, 0, 0)
                    for tr in sem_info['treinos']:
                        pdf.set_x(pdf.l_margin)
                        pdf.set_font("Arial", 'B', 9.5)
                        pdf.set_fill_color(242, 242, 242)
                        linha_dia = limpa_texto(f" {tr['Dia']} | Vol: {tr['Treino']}")
                        pdf.cell(0, 6.5, linha_dia, ln=True, fill=True, align='L', border='LTR')
                        
                        pdf.set_x(pdf.l_margin)
                        pdf.set_font("Arial", '', 9.5)
                        texto_limpo = limpa_texto(tr['Estrutura']).replace('"', " seg")
                        pdf.multi_cell(0, 6, f" {texto_limpo}", align='L', border='LBR')
                    pdf.ln(3.5)
                
                pdf.ln(2)
                pdf.set_x(pdf.l_margin)
                pdf.set_font("Arial", 'B', 8)
                pdf.set_text_color(200, 30, 30)
                pdf.multi_cell(0, 5, "AVISO DE RISCO: A corrida exige LASTRO FISIOLOGICO. Aumentos bruscos de carga e intensidade elevam o risco de lesoes. O acompanhamento de uma equipe multidisciplinar e fundamental para absorver essa planilha com seguranca.", align='L')
                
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
