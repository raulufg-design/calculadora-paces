import streamlit as st
import pandas as pd
from datetime import date, timedelta
import math

st.set_page_config(page_title="Evolution Run - Periodização", page_icon="🏃", layout="centered")

# CSS Minimalista e Separação Visual dos Botões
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
    /* Botão Grátis */
    .btn-gratis > button {
        background-color: #1a1a1a; color: #00AEEF; font-weight: 700; border: 1px solid #00AEEF;
        height: 55px; border-radius: 8px; font-size: 15px; transition: 0.3s; width: 100%;
    }
    .btn-gratis > button:hover { background-color: #00AEEF; color: #fff; }
    
    /* Botão VIP (Premium) */
    .btn-vip > button {
        background: linear-gradient(135deg, #00AEEF 0%, #006b8f 100%);
        color: white; font-weight: 700; border: none; height: 60px;
        border-radius: 8px; font-size: 16px; transition: 0.3s; width: 100%; margin-top: 10px;
    }
    .btn-vip > button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(0,174,239,0.4); }
    
    .link-comprar {
        font-size: 0.85rem; color: #00AEEF; text-decoration: none; display: block;
        margin-top: -5px; margin-bottom: 20px; font-weight: bold;
    }
    .disclaimer-planilha {
        background-color: rgba(255, 170, 0, 0.1); border-left: 4px solid #FFAA00;
        padding: 15px; border-radius: 5px; margin-top: 20px; font-size: 0.85rem;
        color: #ffd480; line-height: 1.4;
    }
    [data-testid="stDataFrame"] { width: 100%; }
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
st.markdown("### 1️⃣ Descubra suas Zonas Atuais")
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
# SEÇÃO 2: ÁREA VIP (PERIODIZAÇÃO E PLANILHA)
# ==========================================
st.markdown("---")
st.markdown("### 🚀 2️⃣ Planejamento VIP (Recorde Pessoal)")
st.write("Insira seus dados completos, a data da sua prova e seu código para gerar a periodização exata.")

col1, col2 = st.columns(2)
with col1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado", placeholder="Ex: 4500 (Opcional)", key="t_alvo")
    volume_sem = st.number_input("Seu Volume Atual (km/semana)", min_value=15, max_value=120, value=30, step=5)
    senha_vip = st.text_input("Código VIP", type="password", placeholder="Insira o código")
with col2:
    data_prova = st.date_input("Data da Prova Alvo", min_value=date.today() + timedelta(days=7))
    dias_treino = st.selectbox("Dias de treino na semana", [3, 4, 5, 6])
    
wpp_venda = "https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Como%20faço%20para%20comprar%20um%20Código%20VIP%20e%20liberar%20meu%20planejamento%20de%20prova?"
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
                ref_alvo_sec = pace_alvo_sec * fator
                
                # CÁLCULO DE SEMANAS ATÉ A PROVA
                dias_restantes = (data_prova - date.today()).days
                semanas_totais = math.ceil(dias_restantes / 7)
                
                st.success(f"Código validado! Faltam {semanas_totais} semanas para a sua prova.")
                st.divider()
                
                # 1. PACES DO RECORDE
                st.subheader(f"🎯 Ritmos para o Novo Recorde")
                v1, v2, v3 = st.columns(3)
                v1.metric("Pace Alvo (Prova)", formatar_pace(pace_alvo_sec))
                v2.metric("Z4 Alvo (Limiar)", f"{formatar_pace(ref_alvo_sec + 5)} a {formatar_pace(ref_alvo_sec + 20)}")
                v3.metric("Tiros 1000m (Z5)", formatar_pace(ref_alvo_sec - 10))
                
                # 2. MACROCICLO (PERIODIZAÇÃO ATÉ A PROVA)
                st.divider()
                st.subheader("📅 Macrociclo: Evolução até a Prova")
                if semanas_totais < 3:
                    st.warning("A prova está muito próxima! Foco apenas em Polimento e descanso ativo.")
                else:
                    macrociclo = []
                    # Limita a 16 semanas para não gerar uma tabela infinita
                    ciclo_exibicao = min(semanas_totais, 16) 
                    
                    for sem in range(1, ciclo_exibicao + 1):
                        semanas_faltando = ciclo_exibicao - sem
                        
                        if semanas_faltando <= 1:
                            fase = "Polimento (Tapering)"
                            vol_calculado = round(volume_sem * (0.5 if semanas_faltando == 0 else 0.75))
                            foco = "Redução de volume, manter intensidade leve e descanso pré-prova."
                        elif sem <= (ciclo_exibicao * 0.4):
                            fase = "Base Aeróbica"
                            # Aumenta até 20% do volume original
                            vol_calculado = round(volume_sem * (1 + (sem * 0.05))) 
                            foco = "Z1 e Z2. Construção de volume e fortalecimento."
                        else:
                            fase = "Fase Específica"
                            vol_calculado = round(volume_sem * 1.2) # Pico de volume mantido
                            foco = "Treinos de Limiar (Z4) e Tiros no Pace de Prova."
                            
                        macrociclo.append({
                            "Semana": f"Semana {sem}",
                            "Fase": fase,
                            "Volume Alvo": f"{vol_calculado} km",
                            "Foco Fisiológico": foco
                        })
                    
                    df_macro = pd.DataFrame(macrociclo)
                    st.dataframe(df_macro, hide_index=True)

                # 3. MICROCICLO (DIVISÃO SEMANAL)
                st.divider()
                st.subheader(f"🗓️ Microciclo Estático (Exemplo de Distribuição)")
                
                vol_longo = round(volume_sem * 0.35)
                vol_tiros = round(volume_sem * 0.15)
                vol_limiar = round(volume_sem * 0.20)
                vol_leve = volume_sem - (vol_longo + vol_tiros + vol_limiar)
                
                planilha = []
                if dias_treino == 3:
                    planilha = [
                        {"Dia": "Dia 1", "Treino": "Tiros (Z5)", "Metragem": f"{vol_tiros} km", "Instruções": f"Tiros no Pace Alvo + Aquecimento Z1"},
                        {"Dia": "Dia 2", "Treino": "Limiar (Z4)", "Metragem": f"{vol_limiar + round(vol_leve*0.5)} km", "Instruções": "Rodagem firme"},
                        {"Dia": "Dia 3", "Treino": "Longo (Z2)", "Metragem": f"{vol_longo + round(vol_leve*0.5)} km", "Instruções": "Endurance puro"}
                    ]
                elif dias_treino == 4:
                    planilha = [
                        {"Dia": "Dia 1", "Treino": "Tiros (Z5)", "Metragem": f"{vol_tiros} km", "Instruções": f"Aquecimento + Tiros de pista"},
                        {"Dia": "Dia 2", "Treino": "Limiar (Z4)", "Metragem": f"{vol_limiar} km", "Instruções": "Treino contínuo desconfortável"},
                        {"Dia": "Dia 3", "Treino": "Rodagem (Z1)", "Metragem": f"{round(vol_leve)} km", "Instruções": "Recuperação leve"},
                        {"Dia": "Dia 4", "Treino": "Longo (Z2)", "Metragem": f"{vol_longo} km", "Instruções": "Treino chave em Z2"}
                    ]
                elif dias_treino >= 5:
                    planilha = [
                        {"Dia": "Dia 1", "Treino": "Rodagem (Z1)", "Metragem": f"{round(vol_leve * 0.4)} km", "Instruções": "Soltura regenerativa"},
                        {"Dia": "Dia 2", "Treino": "Tiros (Z5)", "Metragem": f"{vol_tiros} km", "Instruções": "Velocidade e VO2"},
                        {"Dia": "Dia 3", "Treino": "Limiar (Z4)", "Metragem": f"{vol_limiar} km", "Instruções": "Sustentação de pace"},
                        {"Dia": "Dia 4", "Treino": "Rodagem (Z2)", "Metragem": f"{round(vol_leve * 0.6)} km", "Instruções": "Endurance moderado"},
                        {"Dia": "Dia 5", "Treino": "Longo (Z2)", "Metragem": f"{round(volume_sem * 0.30)} km", "Instruções": "Volume principal"}
                    ]
                    if dias_treino == 6:
                        planilha.insert(3, {"Dia": "Extra", "Treino": "Regenerativo", "Metragem": "5 km", "Instruções": "Limpeza de lactato (Z1)"})

                df_micro = pd.DataFrame(planilha)
                st.dataframe(df_micro, hide_index=True)
                
                # AVISO FINAL (DISCLAIMER)
                st.markdown("""
                <div class="disclaimer-planilha">
                    <strong>⚠️ AVISO PROFISSIONAL:</strong> Esta periodização foi gerada por um algoritmo matemático estático. <br><br>
                    <strong>A corrida segura não é exata.</strong> Se você ficar doente, perder treinos ou sentir dores, o algoritmo não sabe adaptar a sua carga. Para evoluir com segurança e ajustes humanizados semanais, <strong>contrate a assessoria de um Profissional de Educação Física.</strong>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"[💬 Iniciar Acompanhamento com a Evolution Run](https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Gerei%20minha%20periodização%20aqui%20na%20calculadora%20VIP.%20Gostaria%20de%20dar%20o%20próximo%20passo%20e%20fazer%20o%20acompanhamento%20individual%20com%20a%20assessoria.)")
                
            except ValueError:
                st.error("Erro nos números. Certifique-se de preencher o tempo inicial e o tempo alvo.")
        else:
            st.error("🔒 Código VIP incorreto ou inválido. Tente novamente ou adquira um passe.")
    else:
        st.warning("⚠️ Por favor, preencha a Distância, seu Tempo Atual e seu Tempo Alvo para o VIP funcionar.")
