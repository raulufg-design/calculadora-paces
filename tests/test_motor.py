"""Testes de regressão do motor da calculadora (app.py).

O app.py é um script Streamlit e não pode ser importado diretamente
(os widgets executam na importação). Por isso as funções puras do
motor são extraídas por AST do arquivo e executadas num namespace
isolado — mesma técnica da auditoria de 07/12/2026.

Cobre as falhas F1–F14 da auditoria: parser estrito, pace plausível,
polimento, tetos, invariante soma = volume em força bruta, dia de
qualidade, pré-longo e prazos mínimos.
"""

import ast
import itertools
import math
from datetime import date, timedelta
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parent.parent / "app.py"

FUNCOES_PURAS = {
    "converter_para_minutos",
    "formatar_pace",
    "erro_tempo",
    "validar_entradas_vip",
    "obter_recomendacao_dias",
    "semanas_polimento_por_distancia",
    "escolher_estimulos_qualidade",
    "encontrar_dia_pre_longo",
    "escolher_dia_qualidade_2",
    "montar_estrutura_qualidade",
    "planejar_semanas",
    "distribuir_volumes_proporcionais",
    "_nivel",
}

CONSTANTES = {
    "PACE_MIN_SEG_KM",
    "PACE_MAX_SEG_KM",
    "PRAZO_MINIMO_SEMANAS",
    "TETO_VOLUME_SEMANAL",
    "TETO_LONGAO_KM",
    "MAX_SEMANAS_EXIBIDAS",
    "distancias",
    "dias_semana_ordem",
}


def _extrair_motor():
    """Executa só as funções puras e as constantes de app.py."""
    arvore = ast.parse(APP.read_text(encoding="utf-8"))
    nos = []
    for no in arvore.body:
        if isinstance(no, ast.FunctionDef) and no.name in FUNCOES_PURAS:
            nos.append(no)
        elif isinstance(no, ast.Assign):
            alvos = {t.id for t in no.targets if isinstance(t, ast.Name)}
            if alvos & CONSTANTES:
                nos.append(no)
    modulo = ast.Module(body=nos, type_ignores=[])
    # Os imports do app (streamlit, pandas, ...) NÃO são executados: as
    # funções puras só precisam de math e datetime, injetados aqui.
    ns = {"__name__": "motor_extraido", "math": math, "date": date, "timedelta": timedelta}
    exec(compile(modulo, str(APP), "exec"), ns)  # noqa: S102 - fonte do próprio repo
    return ns


MOTOR = _extrair_motor()
converter_para_minutos = MOTOR["converter_para_minutos"]
formatar_pace = MOTOR["formatar_pace"]
validar_entradas_vip = MOTOR["validar_entradas_vip"]
distribuir = MOTOR["distribuir_volumes_proporcionais"]
planejar = MOTOR["planejar_semanas"]
montar_q = MOTOR["montar_estrutura_qualidade"]
encontrar_pre = MOTOR["encontrar_dia_pre_longo"]
escolher_q2 = MOTOR["escolher_dia_qualidade_2"]
TETO_LONGAO = MOTOR["TETO_LONGAO_KM"]
TETO_VOL = MOTOR["TETO_VOLUME_SEMANAL"]

DISTANCIAS = ["3 km", "5 km", "10 km", "15 km", "21 km", "42 km"]
NIVEIS = ["Iniciante", "Intermediário", "Avançado"]
FASES = ["Base Aeróbica", "Fase Específica", "Polimento (Tapering)"]
DIAS_7 = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


def _dias(n):
    return DIAS_7[:n]


# ---------------------------------------------------------------- F6
@pytest.mark.parametrize(
    "entrada,esperado",
    [("50:00", 50.0), ("1:23:45", 83.75), ("5000", 50.0), ("12345", 83.75)],
)
def test_converter_validos(entrada, esperado):
    assert converter_para_minutos(entrada) == pytest.approx(esperado)


@pytest.mark.parametrize(
    "entrada",
    ["50:99", "12:60", "-5:00", "50.5", "1,5", "12:34:56:78", "1::30", "abc", ""],
)
def test_converter_invalidos(entrada):
    with pytest.raises(ValueError):
        converter_para_minutos(entrada)


# ---------------------------------------------------------------- F5/F10
def test_formatar_pace_negativo_e_horas():
    with pytest.raises(ValueError):
        formatar_pace(-31)
    assert formatar_pace(3600) == "1:00:00"


@pytest.mark.parametrize(
    "atual,alvo,dist_teste,dist_alvo",
    [
        ("240:00", "03:00", "42 km", "42 km"),  # pace 4,3 s/km
        ("60:00", "20:00", "10 km", "10 km"),   # 2:00/km
        ("15:00", "600:00", "3 km", "3 km"),    # 200:00/km
    ],
)
def test_pace_implausivel_rejeitado(atual, alvo, dist_teste, dist_alvo):
    erro = validar_entradas_vip(
        atual, alvo, date.today() + timedelta(days=90), dist_teste, dist_alvo
    )
    assert erro is not None
    assert "plausível" in erro


def test_alvo_mais_lento_que_atual_rejeitado():
    erro = validar_entradas_vip(
        "50:00", "60:00", date.today() + timedelta(days=90), "10 km", "10 km"
    )
    assert erro is not None
    assert "mais rápido" in erro


def test_alvo_comparado_em_pace_entre_distancias_diferentes():
    # Teste de 10 km em 60:00 (6:00/km) e alvo de 42 km em 200:00
    # (4:44/km): o alvo é MAIS RÁPIDO em pace, embora o tempo absoluto
    # seja maior — não pode ser rejeitado como "mais lento".
    ok = validar_entradas_vip(
        "60:00", "200:00", date.today() + timedelta(days=90), "10 km", "42 km"
    )
    assert ok is None
    # O inverso (alvo mais lento em pace) é rejeitado.
    erro = validar_entradas_vip(
        "50:00", "240:00", date.today() + timedelta(days=90), "10 km", "42 km"
    )
    assert erro is not None


def test_tempo_gratis_invalido_rejeitado():
    # F6: a seção gratuita usa a mesma validação (erro_tempo).
    assert MOTOR["erro_tempo"]("-5:00", "10 km", "Tempo") is not None
    assert MOTOR["erro_tempo"]("0:00", "10 km", "Tempo") is not None
    assert MOTOR["erro_tempo"]("999999", "10 km", "Tempo") is not None
    assert MOTOR["erro_tempo"]("50:00", "10 km", "Tempo") is None


# ---------------------------------------------------------------- F1/F3/F4
def test_ciclo_longo_polimento_relativo_a_prova():
    semanas = planejar(30, 52, "42 km", "Intermediário")
    assert len(semanas) == 52
    assert not any("Polimento" in s["fase"] for s in semanas[:24])
    assert all("Polimento" in s["fase"] for s in semanas[-4:])


def test_polimento_nunca_excede_base():
    semanas = planejar(5, 8, "42 km", "Iniciante")
    vols = [s["volume"] for s in semanas]
    assert vols == [5, 6, 6, 5, 4, 3, 3, 3]


def test_teto_volume_e_longao():
    for nivel, teto in TETO_VOL.items():
        assert max(s["volume"] for s in planejar(200, 12, "3 km", nivel)) <= teto
    for dist in DISTANCIAS:
        vols = distribuir(160, _dias(5), "Sábado", "Segunda", "Quarta", "Sexta",
                           "Avançado", "Base Aeróbica", dist)
        assert vols["Sábado"] <= TETO_LONGAO[dist]


# ---------------------------------------------------------------- F2
def test_distribuicao_soma_exata_forca_bruta():
    for v_sem, n_dias, fase, nivel, dist in itertools.product(
        range(5, 201), range(2, 8), FASES, NIVEIS, DISTANCIAS
    ):
        dias = _dias(n_dias)
        longo = dias[-1]
        outros = [d for d in dias if d != longo]
        pre = encontrar_pre(dias, longo)
        q2 = escolher_q2(outros, pre)
        vols = distribuir(v_sem, dias, longo, outros[0], q2, pre, nivel, fase, dist)
        assert sum(vols.values()) == v_sem, (v_sem, n_dias, fase, nivel, dist, vols)
        assert vols[longo] <= TETO_LONGAO[dist]


# ---------------------------------------------------------------- F7/F8/F9
@pytest.mark.parametrize("vol_dia", [1, 2, 3, 4, 6, 10])
@pytest.mark.parametrize("dist_parte", [2, 4, 6])
def test_estrutura_qualidade_soma_vol_dia(vol_dia, dist_parte):
    vol, estrutura = montar_q(vol_dia, dist_parte, "Tiros", "05:00", "06:00")
    assert vol == vol_dia
    if vol_dia >= 3:
        parte = min(dist_parte, vol_dia - 2)
        assert estrutura.startswith(f"{vol_dia - parte - 1}km Aq (05:00) + Tiros + 1km Desaq (06:00)")


def test_dia_q2_nunca_eh_pre_longo():
    dias = ["Segunda", "Quarta", "Sexta", "Sábado"]
    assert encontrar_pre(dias, "Sábado") == "Sexta"
    assert escolher_q2(["Segunda", "Quarta", "Sexta"], "Sexta") == "Quarta"


@pytest.mark.parametrize(
    "dist,semanas", [("3 km", 4), ("5 km", 4), ("10 km", 4), ("15 km", 8), ("21 km", 8), ("42 km", 12)]
)
def test_prazo_minimo_por_distancia(dist, semanas):
    # Tempos plausíveis para a distância-alvo (e para a distância-teste,
    # aqui a mesma): o que se testa é só o prazo mínimo.
    if dist in ("3 km", "5 km"):
        base = {"tempo_atual": "30:00", "tempo_alvo": "25:00"}
    elif dist == "10 km":
        base = {"tempo_atual": "60:00", "tempo_alvo": "50:00"}
    elif dist in ("15 km", "21 km"):
        base = {"tempo_atual": "120:00", "tempo_alvo": "100:00"}
    else:
        base = {"tempo_atual": "180:00", "tempo_alvo": "150:00"}
    curto = validar_entradas_vip(
        base["tempo_atual"], base["tempo_alvo"],
        date.today() + timedelta(weeks=semanas - 1), dist, dist,
    )
    assert curto is not None
    ok = validar_entradas_vip(
        base["tempo_atual"], base["tempo_alvo"],
        date.today() + timedelta(weeks=semanas), dist, dist,
    )
    assert ok is None


def test_volume_menor_que_dias_rejeitado():
    erro = validar_entradas_vip(
        "60:00", "50:00", date.today() + timedelta(days=90),
        "10 km", "10 km", volume_sem=5, n_dias=7,
    )
    assert erro is not None
