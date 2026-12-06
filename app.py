import streamlit as st
import pandas as pd
from datetime import date, timedelta
import math
import io
from fpdf import FPDF
import matplotlib.pyplot as plt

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
    else:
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
    else:
        return 4

def escolher_estimulos_qualidade(sem, fase, dist_nome, experiencia, p_Z2, p_Z3, p_Z4, p_Z5, p_Z6):
    is_curta_media = dist_nome in ["3 km", "5 km", "10 km"]
    is_iniciante = "Iniciante" in experiencia

    if "Polimento" in fase:
        primario = {
            "dist_parte": 3,
            "desc_parte": f"Ativação de Ritmo: 2km Limiar ({p_Z4}) + 4x 200m Velocidade ({p_Z6}) c/ 1' rec"
        }
        secundario = {
            "dist_parte": 2,
            "desc_parte": f"Fartlek Leve de Reatividade: 4x (300m Z5 [{p_Z5}] / 300m Z2 [{p_Z2}])"
        }
        return primario, secundario

    if "Base" in fase:
        ciclo_base = [
            {
                "dist_parte": 4,
                "desc_parte": f"Fartlek Aeróbico: 4km alternando 1km Moderado ({p_Z3}) / 1km Leve ({p_Z2})"
            },
            {
                "dist_parte": 2,
                "desc_parte": "Rampa de Força: 10x 100m subida firme (esforço forte) c/ descida leve"
            },
            {
                "dist_parte": 3,
                "desc_parte": f"Tiros de Coordenação: 8x 200m ({p_Z5 if is_iniciante else p_Z6}) c/ 1' rec"
            },
            {
                "dist_parte": 4,
                "desc_parte": f"Fartlek Progressivo: 4km com trechos de 500m em Z3/Z4 ({p_Z3} a {p_Z4}) / 500m Z2"
            },
        ]
        primario = ciclo_base[(sem - 1) % len(ciclo_base)]
        secundario = {
            "dist_parte": 2,
            "desc_parte": "Rampa Curta: 8x 100m subida controlada c/ descida leve"
        }
        return primario, secundario

    if is_curta_media:
        pool_especifico = [
            {
                "dist_parte": 4,
                "desc_parte": f"Tiros 400m (VO2/Ritmo): 8x 400m ({p_Z5}) c/ 1' rec"
            },
            {
                "dist_parte": 4,
                "desc_parte": f"Limiar de Lactato: 4km contínuos em Ritmo de Limiar ({p_Z4})"
            },
            {
                "dist_parte": 3,
                "desc_parte": f"Tiros 200m + Rampa: 8x 200m ({p_Z6}) c/ 45\" rec + 6x 100m subida"
            },
            {
                "dist_parte": 5,
                "desc_parte": f"Tiros 1000m (Sustentação): 4x 1000m ({p_Z5 if not is_iniciante else p_Z4}) c/ 2' rec"
            },
            {
                "dist_parte": 4,
                "desc_parte": f"Fartlek Específico: 4km alternando 500m Z5 ({p_Z5}) / 500m Z2 ({p_Z2})"
            },
        ]
        sec_pool = [
            {
                "dist_parte": 3,
                "desc_parte": f"Tiros Curtos 200m: 10x 200m ({p_Z6}) c/ 45\" rec"
            },
            {
                "dist_parte": 3,
                "desc_parte": f"Limiar Fracionado: 3x 1000m ({p_Z4}) c/ 1'30\" rec"
            },
        ]
    else:
        pool_especifico = [
            {
                "dist_parte": 6,
                "desc_parte": f"Limiar Fracionado: 3x 2000m ({p_Z4}) c/ 2'30\" rec"
            },
            {
                "dist_parte": 5,
                "desc_parte": f"Tiros 1000m (VO2/Limiar): 5x 1000m ({p_Z5 if not is_iniciante else p_Z4}) c/ 2' rec"
            },
            {
                "dist_parte": 6,
                "desc_parte": f"Tempo Run (Limiar Contínuo): 6km em Ritmo de Limiar ({p_Z4})"
            },
            {
                "dist_parte": 4,
                "desc_parte": f"Tiros 400m + Rampa: 6x 400m ({p_Z5}) c/ 1' rec + 6x 100m subida"
            },
            {
                "dist_parte": 5,
                "desc_parte": f"Fartlek de Prova: 5km alternando 1km Z4 ({p_Z4}) / 1km Z2 ({p_Z2})"
            },
        ]
        sec_pool = [
            {
                "dist_parte": 4,
                "desc_parte": f"Tiros 400m (Economia): 8x 400m ({p_Z5}) c/ 1' rec"
            },
            {
                "dist_parte": 3,
                "desc_parte": f"Tiros 200m + Rampa: 6x 200m ({p_Z6}) c/ 45\" rec + 6x 100m subida"
            },
        ]

    primario = pool_especifico[(sem - 1) % len(pool_especifico)]
    secundario = sec_pool[(sem - 1) % len(sec_pool)]
    if secundario["desc_parte"][:10].lower() == primario["desc_parte"][:10].lower() and len(sec_pool) > 1:
        secundario = sec_pool[sem % len(sec_pool)]

    return primario, secundario

def encontrar_dia_pre_longo(dias_ordenados, dia_longo):
    if len(dias_ordenados) < 3 or dia_longo not in dias_ordenados:
        return None
    idx_longo = dias_ordenados.index(dia_longo)
    candidato = dias_
