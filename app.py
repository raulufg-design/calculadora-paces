import streamlit as st
import pandas as pd
from datetime import date, timedelta
import math
import io
import os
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
    /* B4: rótulos dos campos em cinza claro sobre o fundo escuro */
    [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p { color: #ededed !important; }
    .stTextInput label, .stSelectbox label, .stNumberInput label, .stDateInput label, .stMultiSelect label { color: #ededed !important; }
    </style>
""", unsafe_allow_html=True)

try:
    st.image("RAUL ROMÃO PNG 2.png", use_container_width=True)
except:
    st.markdown("<h2 class='titulo'>RAUL ROMÃO</h2>", unsafe_allow_html=True)
st.markdown("<div class='subtitulo'>ASSESSORIA ESPORTIVA | PERIODIZAÇÃO</div>", unsafe_allow_html=True)

def _carregar_codigos_vip():
    """Lê os códigos VIP de segredo, sem deixar nenhum código escrito no repo.

    Ordem de leitura: variável de ambiente CODIGOS_VIP, depois st.secrets.
    Aceita uma string com códigos separados por vírgula ou uma lista.
    Se nada estiver configurado, devolve um conjunto vazio e o acesso VIP
    fica bloqueado (não libera por padrão).
    """
    valores = [os.environ.get("CODIGOS_VIP", "")]
    try:
        segredo = st.secrets.get("CODIGOS_VIP", "")
    except Exception:
        segredo = ""
    if isinstance(segredo, str):
        valores.append(segredo)
    elif isinstance(segredo, (list, tuple)):
        valores.extend(str(v) for v in segredo)
    codigos = set()
    for valor in valores:
        for codigo in str(valor).split(","):
            codigo = codigo.strip().upper()
            if codigo:
                codigos.add(codigo)
    return codigos


codigos_validos = _carregar_codigos_vip()
dias_semana_ordem = {"Segunda": 0, "Terça": 1, "Quarta": 2, "Quinta": 3, "Sexta": 4, "Sábado": 5, "Domingo": 6}

# ==========================================
# CONSTANTES DO MOTOR (decisões de treino)
# ==========================================
# Valores conservadores, documentados no README para validação do
# treinador. Manter sincronizado com evolution-run/main.py, que tem as
# mesmas constantes (o motor é duplicado nos dois apps; a unificação
# num pacote evolution_core é um próximo passo — ver README).
# Pace plausível por distância (min/km): 2:30 (próximo do recorde
# mundial) a 12:00 (trote lento). Fora disso o tempo é rejeitado (F5).
PACE_MIN_SEG_KM = 150   # 2:30 min/km
PACE_MAX_SEG_KM = 720   # 12:00 min/km
# Prazo mínimo (semanas) entre hoje e a prova, por distância (F9).
PRAZO_MINIMO_SEMANAS = {"3 km": 4, "5 km": 4, "10 km": 4, "15 km": 8, "21 km": 8, "42 km": 12}
# Teto de volume semanal (km/sem) por nível — a progressão nunca
# passa disso, mesmo com a multiplicação de 1,15/1,25 (F4).
TETO_VOLUME_SEMANAL = {"Iniciante": 80, "Intermediário": 120, "Avançado": 160}
# Teto do treino longo num único dia (km), por distância da prova (F4).
TETO_LONGAO_KM = {"3 km": 12, "5 km": 16, "10 km": 20, "15 km": 24, "21 km": 28, "42 km": 32}
# A planilha exibe no máximo 24 semanas; ciclos mais longos mostram as
# 24 primeiras e avisam que uma nova planilha deve ser gerada quando
# faltarem 24 semanas para a prova. O polimento é sempre relativo à
# data real da prova, nunca à 24ª semana exibida (F1).
MAX_SEMANAS_EXIBIDAS = 24

def converter_para_minutos(tempo_str):
    """Converte um tempo para minutos (float).

    Formatos aceitos (F6 — validação estrita):
    - "MM:SS" (ex.: "50:00") e "HH:MM:SS" (ex.: "1:23:45");
    - só dígitos, no formato compacto do app ("5000" = 50:00,
      "12345" = 1:23:45, "50" = 50 min).
    Regras: segundos e minutos de 00 a 59, sem sinal de menos, sem
    ponto/vírgula decimal (nada de "50.5" virando 50:05) e sem partes
    vazias. Qualquer outra coisa levanta ValueError.
    """
    t = str(tempo_str).strip()
    if not t or "-" in t or "." in t or "," in t:
        raise ValueError(f"Tempo inválido: {tempo_str!r}")
    if ":" in t:
        partes = t.split(":")
        if len(partes) not in (2, 3) or not all(p.isdigit() for p in partes):
            raise ValueError(f"Tempo inválido: {tempo_str!r}")
        nums = [int(p) for p in partes]
        if len(nums) == 2:
            # MM:SS — os minutos não têm teto (ex.: "600:00" = 600 min);
            # só os segundos vão de 00 a 59.
            horas, minutos, segundos = 0, nums[0], nums[1]
            if not 0 <= segundos <= 59:
                raise ValueError(f"Tempo inválido: {tempo_str!r}")
        else:
            # HH:MM:SS — minutos e segundos de 00 a 59.
            horas, minutos, segundos = nums
            if not (0 <= segundos <= 59 and 0 <= minutos <= 59):
                raise ValueError(f"Tempo inválido: {tempo_str!r}")
        return horas * 60 + minutos + segundos / 60
    if not t.isdigit() or len(t) > 6:
        raise ValueError(f"Tempo inválido: {tempo_str!r}")
    if len(t) <= 2:
        return float(t)
    if len(t) == 3:
        partes = [t[0], t[1:]]            # M:SS
    elif len(t) == 4:
        partes = [t[:2], t[2:]]           # MM:SS
    elif len(t) == 5:
        partes = [t[0], t[1:3], t[3:]]    # H:MM:SS
    else:
        partes = [t[:2], t[2:4], t[4:]]   # HH:MM:SS
    nums = [int(p) for p in partes]
    if len(nums) == 2:
        horas, minutos, segundos = 0, nums[0], nums[1]
        if not 0 <= segundos <= 59:
            raise ValueError(f"Tempo inválido: {tempo_str!r}")
    else:
        horas, minutos, segundos = nums
        if not (0 <= segundos <= 59 and 0 <= minutos <= 59):
            raise ValueError(f"Tempo inválido: {tempo_str!r}")
    return horas * 60 + minutos + segundos / 60

def erro_tempo(tempo_str, dist_nome, rotulo):
    """Devolve a mensagem de erro se o tempo for inválido para a
    distância, ou None se estiver válido.

    Valida o formato (converter_para_minutos) e a plausibilidade do
    pace: entre 2:30 e 12:00 min/km (F5). Sem distância conhecida, usa
    o intervalo global antigo (3–600 min) como fallback.
    """
    try:
        minutos = converter_para_minutos(tempo_str)
    except (ValueError, TypeError):
        return f"{rotulo} inválido: digite um tempo válido (Ex: 50:00)."
    dist_km = distancias.get(dist_nome)
    if dist_km is None:
        if not 3 <= minutos <= 600:
            return f"{rotulo} fora do intervalo esperado (entre 3 e 600 minutos)."
        return None
    pace = (minutos / dist_km) * 60
    if pace < PACE_MIN_SEG_KM or pace > PACE_MAX_SEG_KM:
        return (
            f"{rotulo} fora do plausível para {dist_nome}: pace de "
            f"{formatar_pace(pace)} min/km "
            f"(aceito entre 2:30 e 12:00 min/km)."
        )
    return None

def validar_entradas_vip(tempo_atual, tempo_alvo, data_prova, dist_teste, dist_alvo, volume_sem=None, n_dias=None):
    """Valida tempos, data, volume e dias da prova-alvo (VIP).

    - Tempos: formato estrito + pace plausível por distância (2:30 a
      12:00 min/km); o alvo precisa ser mais rápido que o atual (F5).
    - Data: prazo mínimo por distância da prova-alvo (F9).
    - Volume: ao menos 1 km por dia de treino (F2).
    Devolve uma mensagem de erro em português, ou None se tudo estiver válido.
    """
    erro = erro_tempo(tempo_atual, dist_teste, "Tempo Atual (na distância do teste)")
    if erro:
        return erro
    erro = erro_tempo(tempo_alvo, dist_alvo, "Tempo Alvo")
    if erro:
        return erro
    try:
        min_atual = converter_para_minutos(tempo_atual)
        min_alvo = converter_para_minutos(tempo_alvo)
    except (ValueError, TypeError):
        return "Tempo inválido: digite um tempo válido (Ex: 50:00)."
    # O alvo precisa ser mais rápido que o atual — comparado em PACE,
    # porque o teste e a prova-alvo podem ter distâncias diferentes
    # (ex.: teste de 10 km em 60:00 e alvo de 42 km em 200:00).
    pace_atual = (min_atual / distancias[dist_teste]) * 60
    pace_alvo = (min_alvo / distancias[dist_alvo]) * 60
    if pace_alvo >= pace_atual:
        return (
            "O ritmo alvo precisa ser mais rápido que o ritmo atual "
            "(um alvo mais lento não gera progressão)."
        )
    if volume_sem is not None and n_dias is not None and volume_sem < n_dias:
        return (
            f"Volume semanal ({volume_sem} km) insuficiente para {n_dias} dias "
            f"de treino (mínimo de 1 km/dia)."
        )
    if data_prova < date.today() + timedelta(days=7):
        return "A data da prova deve ser pelo menos 7 dias a partir de hoje."
    if dist_alvo in PRAZO_MINIMO_SEMANAS:
        minimo = date.today() + timedelta(weeks=PRAZO_MINIMO_SEMANAS[dist_alvo])
        if data_prova < minimo:
            return (
                f"Para {dist_alvo} a prova precisa ser daqui a pelo menos "
                f"{PRAZO_MINIMO_SEMANAS[dist_alvo]} semanas."
            )
    return None

def formatar_pace(segundos_totais):
    """Formata segundos como MM:SS (ou H:MM:SS a partir de 60 min).

    Pace negativo é erro de cálculo e levanta ValueError (F5/F10).
    """
    if segundos_totais < 0:
        raise ValueError("Pace negativo — tempo alvo/atual inválido.")
    s_int = int(round(segundos_totais))
    h, resto = divmod(s_int, 3600)
    m, s = divmod(resto, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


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
    """Estímulos de qualidade da semana (versão canônica): pools de 5
    primários + 2 secundários na Fase Específica, com anti-duplicata
    (o secundário nunca repete o primário).
    """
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
    if len(dias_ordenados) < 3 or dia_longo not in dias_ordenados: return None
    idx = dias_ordenados.index(dia_longo)
    candidato = dias_ordenados[(idx - 1) % len(dias_ordenados)]
    outros = [d for d in dias_ordenados if d != dia_longo]
    # Devolve o candidato mesmo quando ele é o dia forte (outros[0]):
    # a precedência é decidida na montagem da tabela, onde o ramo do
    # dia forte vem antes do pré-longo (F8).
    return candidato if len(outros) >= 2 else None

def escolher_dia_qualidade_2(outros_dias, dia_pre_longo):
    """Segundo dia de qualidade: nunca o dia pré-longo (F8) e nunca o
    dia forte (outros_dias[0]). Devolve None se não houver dia livre."""
    candidatos = [d for d in outros_dias[1:] if d != dia_pre_longo]
    return candidatos[0] if candidatos else None

def montar_estrutura_qualidade(vol_dia, dist_parte, desc_parte, p_Z2, p_Z1):
    """Monta "aq + parte + desaq" somando EXATAMENTE vol_dia (F7).

    vol_dia >= 3: desaq de 1 km, parte limitada a vol_dia-2, o resto é
    aquecimento. vol_dia == 2: 1 km de aq + 1 km de parte, sem desaq
    separado. vol_dia == 1: só a parte. Devolve (volume, estrutura).
    """
    if vol_dia >= 3:
        desaq = 1
        parte = min(dist_parte, vol_dia - 2)
        aq = vol_dia - parte - desaq
        return vol_dia, f"{aq}km Aq ({p_Z2}) + {desc_parte} + {desaq}km Desaq ({p_Z1})"
    if vol_dia == 2:
        return vol_dia, f"1km Aq ({p_Z2}) + {desc_parte}"
    return vol_dia, f"{desc_parte}"

def _nivel(experiencia):
    if "Iniciante" in experiencia:
        return "Iniciante"
    if "Avançado" in experiencia:
        return "Avançado"
    return "Intermediário"

def planejar_semanas(volume_semanal, semanas_totais, dist_nome, experiencia):
    """Calcula fase e volume de cada semana do ciclo (1..semanas_totais).

    - O polimento é relativo à data real da prova: semanas_faltando
      conta a partir de semanas_totais, não das semanas exibidas (F1).
    - O polimento nunca excede o volume base do atleta (F3).
    - O volume semanal é travado no teto por nível (F4).
    - Semana 4 de cada ciclo de 4 é deload: 0,90 na Base e 1,00 na
      Fase Específica (0,90 + 0,10 — F14).
    """
    polimento_semanas = semanas_polimento_por_distancia(dist_nome)
    teto = TETO_VOLUME_SEMANAL[_nivel(experiencia)]
    base_fim = max(1, math.floor((semanas_totais - polimento_semanas) * 0.45))
    semanas = []
    for sem in range(1, semanas_totais + 1):
        semanas_faltando = semanas_totais - sem
        posicao_ciclo = (sem - 1) % 4
        mult_vol = 1.05 if posicao_ciclo == 0 else (1.10 if posicao_ciclo == 1 else (1.15 if posicao_ciclo == 2 else 0.90))
        if semanas_faltando < polimento_semanas:
            fase = "Polimento (Tapering)"
            f_pol = {1: 0.70, 2: 0.55, 3: 0.45, 4: 0.35}.get(polimento_semanas - semanas_faltando, 0.45)
            v_sem = min(max(3, round(volume_semanal * f_pol)), volume_semanal, teto)
        elif sem <= base_fim:
            fase = "Base Aeróbica"
            v_sem = min(round(volume_semanal * mult_vol), teto)
        else:
            fase = "Fase Específica"
            v_sem = min(round(volume_semanal * (mult_vol + 0.10)), teto)
        semanas.append({"semana": sem, "fase": fase, "volume": v_sem, "semanas_faltando": semanas_faltando})
    return semanas

def distribuir_volumes_proporcionais(v_sem, dias_ordenados, dia_longo, dia_forte, dia_qualidade_2, dia_pre_longo, experiencia, fase, dist_nome=None):
    """Distribui o volume semanal entre os dias de treino.

    Invariante garantido: a soma dos dias é EXATAMENTE v_sem, em todos
    os casos (método do maior resto). Quando o volume comporta (v_sem
    >= nº de dias, garantido na entrada pelo validador), todo dia tem
    ao menos 1 km; nas semanas de polimento de volumes muito baixos,
    alguns dias ficam com 0 km e a tabela os exibe como Descanso. O
    longo é travado no teto por distância (TETO_LONGAO_KM) quando
    dist_nome é informado (F4). Pesos canônicos: peso do longo 0,36 (Iniciante/Intermediário) e
    0,35 (Avançado); demais dias 0,95/0,82 alternados, forte 1,35
    (1,15 no Polimento), qualidade 2 com 1,10 e pré-longo com 0,68.
    """
    n = len(dias_ordenados)
    if n == 1:
        return {dia_longo: v_sem}
    peso_longo = 0.35 if "Avançado" in experiencia else 0.36
    if "Polimento" in fase:
        peso_longo = 0.32
    vol_longo = round(v_sem * peso_longo)
    if dist_nome in TETO_LONGAO_KM:
        vol_longo = min(vol_longo, TETO_LONGAO_KM[dist_nome])
    # Reserva ao menos 1 km para cada outro dia e ao menos 1 km p/ o longo.
    vol_longo = max(1, min(vol_longo, v_sem - (n - 1)))

    outros = [d for d in dias_ordenados if d != dia_longo]
    pesos = {}
    for idx, d in enumerate(outros):
        if d == dia_forte:
            pesos[d] = 1.15 if "Polimento" in fase else 1.35
        elif d == dia_qualidade_2:
            pesos[d] = 1.10
        elif d == dia_pre_longo:
            pesos[d] = 0.68
        else:
            pesos[d] = 0.95 if idx % 2 == 0 else 0.82

    restante = v_sem - vol_longo
    soma_pesos = sum(pesos.values())
    vols = {dia_longo: vol_longo}
    # Maior resto: piso de cada parte + 1 km para os maiores restos.
    brutos = {d: restante * (pesos[d] / soma_pesos) for d in outros}
    pisos = {d: int(math.floor(brutos[d])) for d in outros}
    sobra = restante - sum(pisos.values())
    ordem = sorted(outros, key=lambda d: (brutos[d] - pisos[d], pesos[d]), reverse=True)
    for d in ordem[:sobra]:
        pisos[d] += 1
    vols.update(pisos)
    # Se v_sem < nº de dias (só acontece nas semanas de polimento de
    # volumes muito baixos), alguns dias ficam com 0 km: a tabela os
    # exibe como Descanso. A soma continua sendo exatamente v_sem.

    # Ajustes finais (da calculadora; preservam a soma): evita dois dias
    # leves com o mesmo volume e rebaixa o pré-longo para o menor leve.
    leves = [d for d in outros if d not in (dia_forte, dia_qualidade_2, dia_pre_longo)]
    if len(leves) >= 2:
        d_a, d_b = leves[0], leves[1]
        if vols[d_a] == vols[d_b] and vols[d_a] > 3:
            vols[d_a] += 1
            vols[d_b] -= 1
    if dia_pre_longo and dia_pre_longo in vols and len(leves) >= 1:
        menor_leve = min(vols[d] for d in leves)
        if vols[dia_pre_longo] > menor_leve and menor_leve > 2:
            diff = vols[dia_pre_longo] - menor_leve
            vols[dia_pre_longo] -= diff
            vols[leves[0]] += diff
    return vols

def _garantir_fontes():
    """Garante os arquivos .ttf das fontes DejaVu, decodificando o .b64 do repo.

    Os .ttf são binários e não vão para o Git pelo conector; o repositório
    guarda só o .b64 (fonte recortada para latim/pontuação) e o .ttf é
    gerado na primeira execução. Se o .ttf já existir, não faz nada.
    Devolve o diretório das fontes.
    """
    import base64

    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    for nome in ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"):
        caminho = os.path.join(pasta, nome)
        if not os.path.exists(caminho):
            with open(caminho + ".b64", "r", encoding="ascii") as f:
                dados = base64.b64decode(f.read())
            with open(caminho, "wb") as f:
                f.write(dados)
    return pasta


def gerar_grafico_volume_pdf(dados_pdf):
    semanas = [f"S{d['semana']}" for d in dados_pdf]
    volumes = [d['volume'] for d in dados_pdf]
    fases = [d['fase'] for d in dados_pdf]

    fig, ax = plt.subplots(figsize=(8.5, 3.0), dpi=180)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#f8fafc")

    x = list(range(len(semanas)))
    ax.plot(x, volumes, color="#0077b6", linewidth=2.5, marker="o", markersize=5.5, zorder=3)
    ax.fill_between(x, volumes, color="#00AEEF", alpha=0.14, zorder=2)

    for idx, fase in enumerate(fases):
        if "Polimento" in fase:
            ax.scatter([x[idx]], [volumes[idx]], color="#e07a00", s=45, zorder=4)

    for idx, vol in enumerate(volumes):
        ax.annotate(
            f"{vol}k",
            (x[idx], volumes[idx]),
            textcoords="offset points",
            xytext=(0, 6),
            ha="center",
            fontsize=7.5,
            fontweight="bold",
            color="#1e293b"
        )

    ax.set_title("EVOLUÇÃO SEMANAL DE VOLUME (KM / SEMANA)", fontsize=9.5, fontweight="bold", color="#0f172a", loc="left", pad=10)
    ax.set_xticks(x)
    ax.set_xticklabels(semanas, fontsize=7.5, color="#334155")
    ax.set_ylabel("Volume (km)", fontsize=8, color="#334155")
    ax.tick_params(axis="y", labelsize=7.5, colors="#475569")
    ax.set_ylim(0, max(volumes) * 1.22 if volumes else 10)
    ax.grid(axis="y", linestyle="--", linewidth=0.6, alpha=0.5, color="#cbd5e1", zorder=1)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")

    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=180)
    plt.close(fig)
    buf.seek(0)
    return buf

distancias = {"3 km": 3, "5 km": 5, "10 km": 10, "15 km": 15, "21 km": 21.097, "42 km": 42.195}

# ==========================================
# SEÇÃO 1: ÁREA GRATUITA
# ==========================================
st.markdown("### 1️⃣ Diagnóstico de Performance (Seu Nível Atual)")
dist_nome = st.selectbox("Qual foi a distância do seu último teste ou prova?", ["3 km", "5 km", "10 km", "15 km", "21 km", "42 km"], key="dist_gratis")
tempo_atual = st.text_input("Tempo Realizado (na distância acima)", placeholder="Ex: 50:00", key="tempo_gratis")

if st.button("CALCULAR DIAGNÓSTICO (GRÁTIS)", type="primary", use_container_width=True):
    if tempo_atual:
        # F6: a seção gratuita agora valida o tempo como as demais
        # (formato estrito + pace plausível para a distância).
        erro_tempo_gratis = erro_tempo(tempo_atual, dist_nome, "Tempo")
        if erro_tempo_gratis:
            st.error(erro_tempo_gratis)
        else:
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
                st.markdown("**Gostou das suas zonas? Gere a periodização completa até a sua prova — PDF com todas as semanas, polimento e gráfico de volume.** Continue na seção 2️⃣ abaixo com o seu código.")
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
    experiencia = st.selectbox("Nível de Experiência", ["Iniciante (Completar a Prova)", "Intermediário (Melhorar Tempo)", "Avançado (Alta Performance)"])

c1, c2 = st.columns(2)
with c1:
    tempo_alvo = st.text_input("Tempo Alvo Desejado (na distância da prova-alvo)", placeholder="Ex: 45:00", key="t_alvo")
    volume_sem = st.number_input("Volume Atual (km/sem)", min_value=5, max_value=200, value=30, step=5)
with c2:
    # F12: a distância da prova-alvo (VIP) é independente da distância
    # do teste da Seção 1 — o padrão é a distância do diagnóstico.
    dist_vip = st.selectbox(
        "Distância da prova-alvo (VIP)",
        ["3 km", "5 km", "10 km", "15 km", "21 km", "42 km"],
        index=["3 km", "5 km", "10 km", "15 km", "21 km", "42 km"].index(dist_nome),
        key="dist_vip",
    )
    # F9: o prazo mínimo depende da distância-alvo.
    data_prova = st.date_input(
        "Data da Prova Alvo",
        min_value=date.today() + timedelta(days=7 * PRAZO_MINIMO_SEMANAS[dist_vip]),
    )

sugestao_dias = obter_recomendacao_dias(dist_vip, experiencia)
sem_polimento = semanas_polimento_por_distancia(dist_vip)
st.info(f"💡 **Recomendação Evolution ({dist_vip} | {experiencia.split(' ')[0]}):** {sugestao_dias}. Polimento programado: **{sem_polimento} semana(s)** antes da prova.")

st.write("**Seleção de Rotina:**")
dias_semana_opcoes = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
dias_selecionados = st.multiselect("Marque os dias que você vai treinar na semana:", dias_semana_opcoes, default=["Terça", "Quinta", "Sábado"])

dia_longo = None
if dias_selecionados:
    dia_longo = st.selectbox("Qual desses dias será o Treino Longo?", dias_selecionados, index=len(dias_selecionados)-1)

st.markdown("<hr style='border-top: 1px dashed #333; margin: 25px 0px;'>", unsafe_allow_html=True)
senha_vip = st.text_input("🔑 Código VIP", type="password", placeholder="Insira o código da assessoria")
wpp_venda = "https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Quero%20comprar%20um%20c%C3%B3digo%20para%20gerar%20minha%20planilha."
st.markdown(f"<a href='{wpp_venda}' target='_blank' class='link-comprar'>Não tem um código? Clique aqui para comprar.</a>", unsafe_allow_html=True)

if st.button("GERAR PERIODIZAÇÃO COMPLETA (VIP)", type="secondary", use_container_width=True):
    if nome_aluno and tempo_atual and tempo_alvo and dias_selecionados and dia_longo:
        if not senha_vip.strip():
            st.warning("🔑 Digite o código VIP.")
        elif senha_vip.strip().upper() in codigos_validos:
            try:
                erro_validacao = validar_entradas_vip(
                    tempo_atual, tempo_alvo, data_prova, dist_nome, dist_vip,
                    volume_sem, len(dias_selecionados),
                )
                if erro_validacao:
                    raise ValueError(erro_validacao)
                min_atual = converter_para_minutos(tempo_atual)
                min_alvo = converter_para_minutos(tempo_alvo)
                dist_km = distancias[dist_vip]
                pace_alvo_sec = (min_alvo / dist_km) * 60
                fator = {3: 1.06, 5: 1.0, 10: 0.93, 15: 0.90, 21.097: 0.88, 42.195: 0.84}[dist_km]
                ref_alvo = pace_alvo_sec * fator
                
                # ZONAS ALVO (CRAVADAS COM 20S DE GAP)
                p_Z1 = f"{formatar_pace(ref_alvo + 70)} a {formatar_pace(ref_alvo + 90)}" 
                p_Z2 = f"{formatar_pace(ref_alvo + 45)} a {formatar_pace(ref_alvo + 65)}"
                p_Z3 = f"{formatar_pace(ref_alvo + 25)} a {formatar_pace(ref_alvo + 45)}"
                p_Z4 = f"{formatar_pace(ref_alvo + 5)} a {formatar_pace(ref_alvo + 25)}"
                p_Z5 = f"{formatar_pace(ref_alvo - 15)} a {formatar_pace(ref_alvo + 5)}"
                p_Z6 = f"{formatar_pace(ref_alvo - 35)} a {formatar_pace(ref_alvo - 15)}"
                
                # Ritmo de Prova Alvo cravado para os longos específicos
                p_Alvo = f"{formatar_pace(pace_alvo_sec - 10)} a {formatar_pace(pace_alvo_sec + 10)}"
                
                dias_restantes = (data_prova - date.today()).days
                semanas_totais = max(1, math.ceil(dias_restantes / 7))

                st.success(f"Projeto VIP liberado para {nome_aluno}! Faltam {semanas_totais} semanas.")
                # F1: o plano exibe no máximo 24 semanas (as primeiras);
                # o polimento é calculado sobre a data real da prova.
                if semanas_totais > MAX_SEMANAS_EXIBIDAS:
                    st.warning(
                        "⚠️ Esta planilha cobre as 24 primeiras semanas do ciclo. "
                        "Gere uma nova planilha quando faltarem 24 semanas para a prova."
                    )

                st.divider()
                st.subheader("📅 Periodização Científica (Ondulatória 3:1 + Polimento)")

                dias_ordenados = sorted(dias_selecionados, key=lambda x: dias_semana_ordem[x])
                outros_dias = [d for d in dias_ordenados if d != dia_longo]

                polimento_semanas = semanas_polimento_por_distancia(dist_vip)
                semanas_planejadas = planejar_semanas(volume_sem, semanas_totais, dist_vip, experiencia)
                ciclo_exibicao = min(semanas_totais, MAX_SEMANAS_EXIBIDAS)
                aviso_ciclo_longo = semanas_totais > MAX_SEMANAS_EXIBIDAS
                dados_pdf = []

                for info_sem in semanas_planejadas[:ciclo_exibicao]:
                    sem = info_sem["semana"]
                    fase = info_sem["fase"]
                    v_sem = info_sem["volume"]
                    semanas_faltando = info_sem["semanas_faltando"]

                    treino_forte_info, treino_sec_info = escolher_estimulos_qualidade(
                        sem=sem,
                        fase=fase,
                        dist_nome=dist_vip,
                        experiencia=experiencia,
                        p_Z2=p_Z2,
                        p_Z3=p_Z3,
                        p_Z4=p_Z4,
                        p_Z5=p_Z5,
                        p_Z6=p_Z6
                    )

                    dia_forte = outros_dias[0] if len(outros_dias) > 0 else None
                    dia_pre_longo = encontrar_dia_pre_longo(dias_ordenados, dia_longo)
                    dia_qualidade_2 = escolher_dia_qualidade_2(outros_dias, dia_pre_longo)

                    vols_dias = distribuir_volumes_proporcionais(
                        v_sem=v_sem,
                        dias_ordenados=dias_ordenados,
                        dia_longo=dia_longo,
                        dia_forte=dia_forte,
                        dia_qualidade_2=dia_qualidade_2,
                        dia_pre_longo=dia_pre_longo,
                        experiencia=experiencia,
                        fase=fase,
                        dist_nome=dist_vip
                    )

                    tabela = []
                    for dia in dias_ordenados:
                        vol_dia = vols_dias[dia]

                        if vol_dia == 0:
                            # Semana de polimento com volume muito baixo:
                            # o dia vira descanso (a soma continua exata).
                            tabela.append({"Dia": dia, "Treino": "0km", "Estrutura": "Descanso — recuperação"})

                        # LOGICA DEFINITIVA DOS TREINOS LONGOS
                        elif dia == dia_longo:
                            # Se for Base, sempre leve. Se for reta final (Fase Específica ou Polimento e <= 6 sem pro fim), bota o bloco em Pace Alvo.
                            if fase in ["Fase Específica", "Polimento (Tapering)"] and semanas_faltando <= 6 and vol_dia >= 6:
                                bloco_perc = 0.25 if "Iniciante" not in experiencia else 0.20
                                bloco_prova = max(1, round(vol_dia * bloco_perc))
                                sobra = vol_dia - bloco_prova
                                desaq_longo = max(1, math.floor(sobra * 0.15))
                                aq_longo = sobra - desaq_longo
                                estr_longo = f"Longo Específico ({vol_dia}km): {aq_longo}km Aq ({p_Z2}) + {bloco_prova}km em Ritmo de Prova Alvo ({p_Alvo}) + {desaq_longo}km Desaq ({p_Z1})"
                            else:
                                estr_longo = f"Treino Longo de Endurance ({vol_dia}km): Rodagem Contínua Leve ({p_Z2})"
                            
                            tabela.append({"Dia": dia, "Treino": f"{vol_dia}km", "Estrutura": estr_longo})
                            
                        elif dia == dia_forte:
                            # F7: aq + parte + desaq soma exatamente vol_dia.
                            vol_forte, estr_forte = montar_estrutura_qualidade(vol_dia, treino_forte_info["dist_parte"], treino_forte_info["desc_parte"], p_Z2, p_Z1)
                            tabela.append({
                                "Dia": dia,
                                "Treino": f"{vol_forte}km",
                                "Estrutura": estr_forte
                            })

                        elif dia == dia_qualidade_2:
                            vol_q2, estr_q2 = montar_estrutura_qualidade(vol_dia, treino_sec_info["dist_parte"], treino_sec_info["desc_parte"], p_Z2, p_Z1)
                            tabela.append({
                                "Dia": dia,
                                "Treino": f"{vol_q2}km",
                                "Estrutura": estr_q2
                            })
                            
                        elif dia == dia_pre_longo:
                            tabela.append({
                                "Dia": dia,
                                "Treino": f"{vol_dia}km",
                                "Estrutura": f"Soltura Leve Pré-Longo ({p_Z2})"
                            })
                            
                        else:
                            tabela.append({
                                "Dia": dia,
                                "Treino": f"{vol_dia}km",
                                "Estrutura": f"Rodagem Contínua Leve ({p_Z2})"
                            })

                    v_sem_real = sum(vols_dias.values())
                    dados_pdf.append({"semana": sem, "fase": fase, "volume": v_sem_real, "treinos": tabela})
                    
                    with st.expander(f"Semana {sem} - {fase} | Volume: {v_sem_real} km"):
                        st.dataframe(pd.DataFrame(tabela), hide_index=True)

                # ==========================================
                # GERAÇÃO DO PDF - IDENTIDADE VISUAL RAUL ROMÃO
                # ==========================================
                st.markdown("<hr style='border-top: 1px dashed #333; margin: 30px 0px;'>", unsafe_allow_html=True)
                st.subheader("📥 Download da Planilha Oficial")
                
                pdf = FPDF()
                pdf.set_auto_page_break(auto=True, margin=12)
                pdf.add_page()
                pasta_fontes = _garantir_fontes()
                pdf.add_font("DejaVu", "", os.path.join(pasta_fontes, "DejaVuSans.ttf"))
                pdf.add_font("DejaVu", "B", os.path.join(pasta_fontes, "DejaVuSans-Bold.ttf"))
                
                # FAIXA PRETA E LOGO
                pdf.set_fill_color(13, 13, 13)
                pdf.rect(0, 0, 210, 45, 'F')
                
                try:
                    pdf.image("RAUL ROMÃO PNG 2.png", x=35, y=5, w=140)
                    pdf.ln(45)
                except:
                    pdf.set_x(pdf.l_margin)
                    pdf.set_font("DejaVu", 'B', 20)
                    pdf.set_text_color(0, 174, 239)
                    pdf.cell(0, 12, "RAUL ROMÃO ASSESSORIA ESPORTIVA", ln=True, align='C')
                    pdf.ln(8)
                
                # DADOS DO ATLETA
                pdf.set_x(pdf.l_margin)
                pdf.set_font("DejaVu", 'B', 12)
                pdf.set_text_color(0, 174, 239)
                pdf.cell(0, 8, "DADOS DO ATLETA E PREPARAÇÃO:", ln=True, align='L')
                
                pdf.set_x(pdf.l_margin)
                pdf.set_font("DejaVu", 'B', 10)
                pdf.set_text_color(40, 40, 40)
                info_atleta = (
                    f"Atleta: {nome_aluno} | Nível: {experiencia.split(' ')[0]}\n"
                    f"Prova Alvo: {dist_vip} | Data: {data_prova.strftime('%d/%m/%Y')} ({semanas_totais} sem. | Polimento: {polimento_semanas} sem.)\n"
                    f"Tempo Atual: {tempo_atual}  >>>  Tempo Alvo: {tempo_alvo}"
                )
                if aviso_ciclo_longo:
                    info_atleta += (
                        "\nATENÇÃO: esta planilha cobre as 24 primeiras semanas do ciclo. "
                        "Gere uma nova planilha quando faltarem 24 semanas para a prova."
                    )
                pdf.multi_cell(0, 6.5, info_atleta, border=1, align='L')
                pdf.ln(5)
                
                # ZONAS DE TREINAMENTO COLORIDAS
                pdf.set_x(pdf.l_margin)
                pdf.set_font("DejaVu", 'B', 11)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(0, 8, "ZONAS DE TREINAMENTO (RITMOS ALVO):", ln=True, align='L')
                
                zonas_linhas = [
                    ("Z1 - Regenerativo / Aq / Desaq", p_Z1, (220, 245, 225), (20, 100, 30)),
                    ("Z2 - Endurance / Leve / Longo", p_Z2, (220, 245, 225), (20, 100, 30)),
                    ("Z3 - Tempo Run", p_Z3, (255, 245, 200), (150, 100, 0)),
                    ("Z4 - Limiar", p_Z4, (255, 245, 200), (150, 100, 0)),
                    ("Z5 - VO2 Max", p_Z5, (250, 215, 215), (150, 20, 20)),
                    ("Z6 - Velocidade / Tiros", p_Z6, (250, 215, 215), (150, 20, 20)),
                ]
                
                pdf.set_font("DejaVu", 'B', 9)
                for nome_z, pace_z, cor_fundo, cor_texto in zonas_linhas:
                    pdf.set_x(pdf.l_margin)
                    pdf.set_fill_color(*cor_fundo)
                    pdf.set_text_color(*cor_texto)
                    pdf.cell(65, 6.5, f" {nome_z}", border=1, fill=True, align='L')
                    pdf.cell(55, 6.5, f" {pace_z}", border=1, fill=True, ln=True, align='L')
                
                pdf.ln(6)
                
                # GRÁFICO DE EVOLUÇÃO SEMANAL — se falhar, o erro fica no
                # log e o PDF avisa no lugar do gráfico (F13).
                try:
                    grafico_buf = gerar_grafico_volume_pdf(dados_pdf)
                    if pdf.get_y() > 215:
                        pdf.add_page()
                    pdf.set_x(pdf.l_margin)
                    pdf.image(grafico_buf, x=pdf.l_margin, y=pdf.get_y(), w=190)
                    pdf.ln(72)
                except Exception as e:
                    print(f"ERRO ao gerar o gráfico de evolução: {e!r}")
                    pdf.set_x(pdf.l_margin)
                    pdf.set_font("DejaVu", '', 9)
                    pdf.set_text_color(150, 25, 25)
                    pdf.cell(0, 6, "Gráfico de evolução indisponível nesta geração.", ln=True)
                    pdf.set_text_color(0, 0, 0)
                    pdf.ln(4)

                # LISTAGEM DOS TREINOS
                for sem_info in dados_pdf:
                    pdf.set_x(pdf.l_margin)
                    pdf.set_font("DejaVu", 'B', 10.5)
                    pdf.set_fill_color(45, 45, 45)
                    pdf.set_text_color(255, 255, 255)
                    cab_sem = f" SEMANA {sem_info['semana']} - {sem_info['fase']} | Volume Total: {sem_info['volume']}km"
                    pdf.cell(0, 7.5, cab_sem, ln=True, fill=True, align='L')
                    
                    pdf.set_text_color(0, 0, 0)
                    for tr in sem_info['treinos']:
                        pdf.set_x(pdf.l_margin)
                        pdf.set_font("DejaVu", 'B', 9.5)
                        pdf.set_fill_color(242, 242, 242)
                        linha_dia = f" {tr['Dia']} | Vol: {tr['Treino']}"
                        pdf.cell(0, 6.5, linha_dia, ln=True, fill=True, align='L', border='LTR')
                        
                        pdf.set_x(pdf.l_margin)
                        pdf.set_font("DejaVu", '', 9.5)
                        pdf.multi_cell(0, 6, f" {tr['Estrutura']}", align='L', border='LBR')
                    pdf.ln(3.5)
                
                # ORIENTAÇÕES FINAIS (DESCONFORTOS E SINAIS DE ALERTA)
                pdf.ln(3)
                pdf.set_x(pdf.l_margin)
                pdf.set_font("DejaVu", 'B', 10)
                pdf.set_text_color(180, 25, 25)
                pdf.cell(0, 6.5, "ORIENTAÇÕES DE SEGURANÇA E SINAIS DE ALERTA DURANTE O TREINO:", ln=True, align='L')
                
                pdf.set_x(pdf.l_margin)
                pdf.set_font("DejaVu", '', 8.5)
                pdf.set_text_color(50, 50, 50)
                texto_final_pdf = (
                    "- O que costuma ser esperado: respiração ofegante proporcional ao ritmo da sessão, fadiga e/ou "
                    "queimação muscular temporária em treinos de limiar e tiros, e leve rigidez muscular inicial que cede com o aquecimento.\n"
                    "- Quando redobrar a atenção: palpitações anormais, dor ou aperto no peito, tontura, mal-estar súbito, "
                    "ou dores articulares/musculares agudas ou recorrentes que alteram a sua biomecânica/passada.\n"
                    "- Nestes casos de alerta: interrompa ou adapte o treino e procure avaliação de um médico, fisioterapeuta e "
                    "do seu profissional de educação física. O lastro fisiológico leva tempo para se adaptar. Respeite as cargas."
                )
                pdf.multi_cell(0, 5, texto_final_pdf, border=1, align='L')
                
                pdf_bytes = bytes(pdf.output())
                
                st.download_button(label="📄 BAIXAR PLANILHA PDF OFICIAL", data=pdf_bytes, file_name="RaulRomao_Assessoria.pdf", mime="application/pdf", type="secondary", use_container_width=True)
                
                st.markdown(f"<div class='disclaimer-planilha'><strong>⚠️ ORIENTAÇÕES DE SEGURANÇA E SINAIS DE ALERTA:</strong><br>O que costuma ser esperado: respiração ofegante proporcional ao ritmo da sessão, fadiga e/ou queimação muscular temporária em treinos de limiar e tiros, e leve rigidez muscular inicial que cede com o aquecimento.<br><br>Quando redobrar a atenção: palpitações anormais, dor ou aperto no peito, tontura, mal-estar subitâneo, ou dores articulares/musculares agudas ou recorrentes que alteram a sua biomecânica/passada.<br><br>Nestes casos de alerta: interrompa ou adapte o treino e procure avaliação de um médico, fisioterapeuta e do seu profissional de educação física. O lastro fisiológico leva tempo para se adaptar. Respeite as cargas.</div>", unsafe_allow_html=True)
                
                st.markdown(f"[💬 Iniciar Acompanhamento Humanizado na Evolution Run](https://api.whatsapp.com/send?phone=5562981045600&text=Oi%20Raul!%20Gerei%20minha%20periodização%20VIP.%20Gostaria%20de%20iniciar%20a%20assessoria%20com%20vocês%20para%20treinar%20com%20segurança.)")
                
            except ValueError as e:
                st.error(str(e) if str(e) else "Erro numérico. Verifique os tempos (Ex: 50:00).")
        else:
            st.error("🔒 Código VIP incorreto. Tente novamente.")
    else:
        st.warning("⚠️ Preencha Nome Completo, o Tempo Realizado (diagnóstico), o Tempo Alvo e os dias de treino para gerar a planilha VIP.")
