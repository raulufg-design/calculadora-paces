import streamlit as st
import pandas as pd
from datetime import date, timedelta
import math

st.set_page_config(page_title="Evolution Run - Periodização", page_icon="🏃", layout="centered")

# CSS Avançado e Botões Destacados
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
    
    /* Botão Grátis (Azul Destacado) */
    .btn-gratis > button {
        background-color: #00AEEF !important; color: white !important; font-weight: 900 !important; 
        border: none !important; height: 60px !important; border-radius: 8px !important; 
        font-size: 16px !important; transition: 0.3s !important; width: 100% !important;
        box-shadow: 0 4px 10px rgba(0, 174, 239, 0.4) !important;
    }
    .btn-gratis > button:hover { background-color: #008CBE !important; transform: translateY(-2px); }
    
    /* Botão VIP (Dourado Premium) */
    .btn-vip > button {
        background: linear-gradient(135deg, #FFD700 0%, #DAA520 100%) !important;
        color: #000000 !important; font-weight: 900 !important; border: none !important; 
        height: 60px !important; border-radius: 8px !important; font-size: 16px !important; 
        transition: 0.3s !important; width: 100% !important; margin-top: 10px !important;
        box-shadow: 0 4px 10px rgba(255, 215, 0, 0.3) !important;
    }
    .btn-vip > button:hover { transform: translateY(-2px); }
    
    .link-comprar {
        font-size: 0.85rem; color: #00AEEF; text-decoration: none; display: block;
        margin-top: -5px; margin-bottom: 20px; font-weight: bold;
    }
    .disclaimer-planilha {
        background-color: rgba(255, 170, 0, 0.1); border-left: 4px solid #FFAA00;
        padding: 15px; border-radius: 5px; margin-top: 20px; font-size: 0.85rem;
        color: #ffd480; line-height: 1.5;
    }
    [data-testid="stDataFrame"] { width: 100%; }
    
    /* Expander Customizado */
    .streamlit-expanderHeader {
        font-weight: bold !important;
        color: #00AEEF !important;
    }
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

distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "21 km": 21.097, "42 km": 42.195}

# ==========================================
# SEÇÃO 1: ÁREA GRATUITA (ISCA)
# ==========================================
st.markdown("### 1️⃣ Zonas Atuais (Sua Base Hoje)")
dist_nome = st.selectbox("Qual foi a distância do seu último teste ou prova?", list(distancias.keys()), key="dist_gratis")
tempo_atual = st.text_input("Tempo Realizado (Ex: 5000 para 50:00)", placeholder="Ex: 5000", key="tempo_gratis")

st.markdown("<div class='btn-gratis'>", unsafe_allow_html=True)
btn_gratis = st.button("CALCULAR ZONAS DE TREINO (GRÁTIS)", use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

if btn_gratis:
    if tempo_atual:
        try:
            min_atual = converter_para_minutos(tempo_atual)
            pace_sec = (min_atual / distancias[dist_nome]) * 60
            fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[distancias[dist_nome]]
            ref_sec = pace_sec * fator
            
            st.success("Zonas calculadas com sucesso!")
            st.subheader("🛡️ Seu Condicionamento Hoje")
            c1, c2, c3 = st.columns(3)
            c1.metric("Z1 (Leve)", f"{formatar_pace(ref_sec + 75)} - {formatar_pace(ref_sec + 105)}")
            c2.metric("Z2 (Endurance)", f"{formatar_pace(ref_sec + 45)} - {formatar_pace(ref_sec + 75)}")
            c3.metric("Z3 (Tempo Run)", f"{formatar_pace(ref_sec + 25)} - {formatar_pace(ref_sec + 45)}")
            
            c4, c5, c6 = st.columns(3)
            c4.metric("Z4 (Limiar)", f"{formatar_pace(ref_sec + 5)} - {formatar_pace(ref_sec + 20)}")
            c5.metric("Z5 (VO2)", f"{formatar_pace(ref_sec - 10)} - {formatar_pace(ref_sec + 5)}")
            c6.metric("Z6 (Velocidade)", f"{formatar_pace(ref_sec - 25)} - {formatar_pace(ref_sec - 10)}")
        except ValueError:
            st.error("Digite um tempo válido (Ex: 5000 ou 25612).")


# ==========================================
# SEÇÃO 2: ÁREA VIP (OBJETIVO ESPECÍFICO)
# ==========================================
st.markdown("---")
st.markdown("### 🚀 2️⃣ Planejamento para Objetivo Específico (Prova Alvo)")
st.write("Gere a sua periodização completa: do macrociclo ao detalhamento dos treinos diários.")

col1, col2 = st.columns(2)
with col1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado", placeholder="Ex: 4500 (Opcional)", key="t_alvo")
    volume_sem = st.number_input("Seu Volume Atual (km/semana)", min_value=15, max_value=120, value=30, step=5)
    senha_vip = st.text_input("Código VIP", type="password", placeholder="Insira o código")
with col2:
    data_prova = st.date_input("Data da Prova Alvo", min_value=date.today() + timedelta(days=7))
    dias_treino = st.selectbox("Dias de treino na semana", [3, 4, 5, 6])
    
wpp_venda = "https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Como%20faço%20para%20comprar%20um%20Código%20VIP%20e%20liberar%20meu%20planejamento%20para%20a%20prova%20alvo?"
st.markdown(f"<a href='{wpp_venda}' target='_blank' class='link-comprar'>Não tem um código? Clique aqui para comprar.</a>", unsafe_allow_html=True)

st.markdown("<div class='btn-vip'>", unsafe_allow_html=True)
btn_vip = st.button("GERAR PERIODIZAÇÃO COMPLETA (VIP)", use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

if btn_vip:
    if tempo_atual and tempo_alvo:
        if senha_vip.upper() in codigos_validos:
            try:
                min_alvo = converter_para_minutos(tempo_alvo)
                pace_alvo_sec = (min_alvo / distancias[dist_nome]) * 60
                fator = {3: 1.06, 5: 1.0, 10: 0.93, 21.097: 0.88, 42.195: 0.84}[distancias[dist_nome]]
                ref_alvo = pace_alvo_sec * fator
                
                # ZONAS ALVO (Strings Formatadas)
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
                
                # 1. PACES DO OBJETIVO ESPECÍFICO (COMPLETO)
                st.divider()
                st.subheader(f"🎯 Zonas de Treinamento (Focadas no Tempo Alvo)")
                z1, z2, z3 = st.columns(3)
                z1.metric("Z1 Alvo (Leve)", p_Z1)
                z2.metric("Z2 Alvo (Endurance)", p_Z2)
                z3.metric("Z3 Alvo (Tempo Run)", p_Z3)
                
                z4, z5, z6 = st.columns(3)
                z4.metric("Z4 Alvo (Limiar)", p_Z4)
                z5.metric("Z5 Alvo (VO2 Máx)", p_Z5)
                z6.metric("Pace Alvo (Prova)", formatar_pace(pace_alvo_sec))
                
                st.write("**Ritmos de Pista Estimados (Base Z5):**")
                t1, t2, t3 = st.columns(3)
                t1.metric("Tiros 400m", p_T400)
                t2.metric("Tiros 800m", formatar_pace((pace_tiro / 1000) * 800))
                t3.metric("Tiros 1000m", p_T1000)
                
                # 2. MACROCICLO E MICROCICLO DIÁRIO
                st.divider()
                st.subheader("📅 Periodização Detalhada (Semana a Semana)")
                st.write("Clique nas semanas abaixo para ver a distribuição exata dos seus treinos.")
                
                ciclo_exibicao = min(semanas_totais, 20) 
                
                for sem in range(1, ciclo_exibicao + 1):
                    semanas_faltando = ciclo_exibicao - sem
                    
                    # Definição do Volume da Semana (Matemática da Periodização)
                    if semanas_faltando <= 1:
                        fase = "Polimento / Tapering (Prova!)"
                        v_sem = round(volume_sem * (0.4 if semanas_faltando == 0 else 0.65))
                    elif sem <= (ciclo_exibicao * 0.4):
                        fase = "Base Aeróbica (Construção)"
                        v_sem = round(volume_sem * (1 + (sem * 0.05))) 
                    else:
                        fase = "Fase Específica (Choque)"
                        v_sem = round(volume_sem * 1.25) 
                        
                    with st.expander(f"Semana {sem} - {fase} | Volume: {v_sem} km"):
                        # Matemática de Distribuição Diária
                        if dias_treino == 3:
                            v_dia1 = max(3, round(v_sem * 0.25))
                            v_dia2 = max(4, round(v_sem * 0.35))
                            v_dia3 = max(5, v_sem - v_dia1 - v_dia2)
                            
                            aq_dq = 1.5 if v_sem < 30 else 2
                            
                            tabela = [
                                {"Dia": "Treino 1 (Tranquilo)", "Total": f"{v_dia1}km", "Estrutura": f"{aq_dq}km Aq (Z1) + {max(1, v_dia1-(aq_dq*2))}km Principal (Z2) + {aq_dq}km Desaq (Z1)"},
                                {"Dia": "Treino 2 (Forte)", "Total": f"{v_dia2}km", "Estrutura": f"{aq_dq}km Aq (Z1) + {max(1, v_dia2-(aq_dq*2))}km Principal (Z4/Tiros) + {aq_dq}km Desaq (Z1)"},
                                {"Dia": "Treino 3 (Longo)", "Total": f"{v_dia3}km", "Estrutura": f"{aq_dq}km Aq (Z1) + {max(2, v_dia3-(aq_dq*2))}km Principal (Z2) + {aq_dq}km Desaq (Z1)"}
                            ]
                        elif dias_treino == 4:
                            v_dia1 = max(3, round(v_sem * 0.20))
                            v_dia2 = max(4, round(v_sem * 0.30))
                            v_dia3 = max(3, round(v_sem * 0.15))
                            v_dia4 = max(5, v_sem - v_dia1 - v_dia2 - v_dia3)
                            
                            aq_dq = 1.5 if v_sem < 40 else 2
                            
                            tabela = [
                                {"Dia": "Treino 1 (Tranquilo)", "Total": f"{v_dia1}km", "Estrutura": f"{aq_dq}km Aq (Z1) + Principal (Z2) + {aq_dq}km Desaq (Z1)"},
                                {"Dia": "Treino 2 (Forte)", "Total": f"{v_dia2}km", "Estrutura": f"{aq_dq}km Aq (Z1) + Principal (Z4/Tiros) + {aq_dq}km Desaq (Z1)"},
                                {"Dia": "Treino 3 (Pré-Longo)", "Total": f"{v_dia3}km", "Estrutura": f"1km Aq (Z1) + Principal (Z1) + 1km Desaq (Z1)"},
                                {"Dia": "Treino 4 (Longo)", "Total": f"{v_dia4}km", "Estrutura": f"{aq_dq}km Aq (Z1) + Principal (Z2/Z3) + {aq_dq}km Desaq (Z1)"}
                            ]
                        else: # 5 ou 6 dias
                            v_dia1 = max(3, round(v_sem * 0.15))
                            v_dia2 = max(4, round(v_sem * 0.25))
                            v_dia3 = max(3, round(v_sem * 0.15))
                            v_dia4 = max(3, round(v_sem * 0.15))
                            v_dia5 = max(5, v_sem - v_dia1 - v_dia2 - v_dia3 - v_dia4)
                            aq_dq = 2
                            
                            tabela = [
                                {"Dia": "Treino 1 (Regenerativo)", "Total": f"{v_dia1}km", "Estrutura": f"Soltura total contínua em Z1"},
                                {"Dia": "Treino 2 (Forte)", "Total": f"{v_dia2}km", "Estrutura": f"{aq_dq}km Aq (Z1) + Principal (Tiros Z5) + {aq_dq}km Desaq (Z1)"},
                                {"Dia": "Treino 3 (Tranquilo)", "Total": f"{v_dia3}km", "Estrutura": f"1km Aq (Z1) + Principal (Z2) + 1km Desaq (Z1)"},
                                {"Dia": "Treino 4 (Pré-Longo)", "Total": f"{v_dia4}km", "Estrutura": f"1km Aq (Z1) + Principal (Z1/Z2) + 1km Desaq (Z1)"},
                                {"Dia": "Treino 5 (Longo)", "Total": f"{v_dia5}km", "Estrutura": f"{aq_dq}km Aq (Z1) + Principal (Z2 Longo) + {aq_dq}km Desaq (Z1)"}
                            ]
                        
                        df_semana = pd.DataFrame(tabela)
                        st.dataframe(df_semana, hide_index=True)
                        st.caption(f"**Paces Referência:** Aq/Desaq ({p_Z1}) | Principal Forte ({p_Z4} ou {p_T1000}) | Longo ({p_Z2})")

                # 3. AVISO FINAL (O PODER DA ASSESSORIA)
                st.markdown("""
                <div class="disclaimer-planilha">
                    <strong>⚠️ ATENÇÃO: AUTO-REGULAÇÃO E RISCOS</strong><br>
                    Esta periodização foi desenhada por um algoritmo matemático estático. A planilha não sabe se você dormiu mal, se teve um dia estressante no trabalho, se gripou ou se sentiu uma dor na canela na quinta-feira.<br><br>
                    <strong>A corrida exige ajustes vivos.</strong> Treinar de forma engessada sem respeitar o feedback do próprio corpo pode levar ao overtraining e lesões. Para um ajuste humanizado, análise de fadiga e segurança na busca do seu Recorde Pessoal, <strong>o acompanhamento de um Profissional de Educação Física é indispensável.</strong>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"[💬 Fazer Assessoria Online com a Evolution Run](https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Gerei%20minha%20periodização%20na%20calculadora%20VIP.%20Gostaria%20de%20dar%20o%20próximo%20passo%20e%20treinar%20sob%20o%20olhar%20de%20vocês%20no%20Sisrun.)")
                
            except ValueError:
                st.error("Erro nos números. Certifique-se de preencher o tempo inicial e o tempo alvo.")
        else:
            st.error("🔒 Código VIP incorreto ou inválido. Tente novamente ou adquira um código.")
    else:
        st.warning("⚠️ Preencha a Distância, seu Tempo Atual e seu Tempo Alvo para o cálculo VIP funcionar.")
