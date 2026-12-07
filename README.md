# Calculadora de Paces — Raul Romão Assessoria

App Streamlit que calcula zonas de treino e gera a planilha de corrida
em PDF. A área VIP (periodização completa) é liberada com um código VIP.

## Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Testes

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -q
```

49 testes (dez/2026): o `app.py` é um script Streamlit e não pode ser
importado, então `tests/test_motor.py` extrai as funções puras do motor
por AST e as testa isoladas — parser estrito, pace plausível, polimento,
tetos, invariante soma = volume em força bruta, dia de qualidade,
pré-longo e prazos mínimos.

## Constantes do motor (decisões de treino — validar com o treinador)

Os valores abaixo são conservadores e vivem no topo de `app.py`
(espelhados em `evolution-run/main.py`). Foram escolhidos na correção
das falhas da auditoria de 07/12/2026 (F1–F14):

| Constante | Valor | Falha |
|---|---|---|
| Pace plausível por distância | 2:30 a 12:00 min/km (alvo e atual) | F5 |
| Prazo mínimo até a prova | 3/5/10 km: 4 sem.; 15/21 km: 8 sem.; 42 km: 12 sem. | F9 |
| Teto de volume semanal | Iniciante 80, Intermediário 120, Avançado 160 km/sem | F4 |
| Teto do longão (um dia) | 3 km: 12, 5 km: 16, 10 km: 20, 15 km: 24, 21 km: 28, 42 km: 32 km | F4 |
| Semanas exibidas no máximo | 24 (as primeiras; com aviso na tela e no PDF para gerar outra quando faltarem 24 sem.) | F1 |
| Polimento | nunca excede o volume base (piso 3 km, sem piso fixo de 10 km) | F3 |
| Volume de entrada (VIP) | 5–200 km/sem (unificado com a API) | — |
| Volume mínimo por nº de dias | volume >= nº de dias de treino (1 km/dia) | F2 |

Outras regras do motor: a soma dos dias de treino é **exatamente** o
volume semanal (método do maior resto); o dia de qualidade soma
exatamente o volume exibido (aq + parte + desaq); o 2º dia de
qualidade nunca cai no dia pré-longo; o tempo alvo precisa ser mais
rápido que o atual; o parser de tempo é estrito (MM:SS ou HH:MM:SS,
segundos 00–59, sem negativos nem decimais ambíguos). A seção VIP tem
seletor próprio de distância da prova-alvo (independente da distância
do teste da Seção 1).

## Unificação do motor de cálculo

O motor é duplicado entre este app e a API (`evolution-run/main.py`).
Em 07/12/2026 as cópias foram alinhadas (correção das falhas F1–F14
da auditoria), com este app como versão canônica onde havia
divergência (pools de estímulos 5+2, travas e pesos da distribuição,
gráfico em `BytesIO`, volume total = soma do efetivamente prescrito).
As 10 funções puras do motor são idênticas nos dois arquivos.

O que continua diferente (intencional): a leitura dos códigos VIP
(aqui: variável de ambiente e depois `st.secrets`; na API: só a
variável) e a projeção de tempos (Riegel), que só existe na seção
gratuita daqui.

**Próximo passo (não feito agora):** extrair um pacote compartilhado
`evolution_core` com as funções puras e as constantes e usá-lo nos
dois apps. A auditoria de 07/12/2026 recomendou corrigir primeiro as
falhas altas (F1–F5) nas duas cópias — feito nesta versão — e só então
extrair o core, para não congelar os bugs num pacote compartilhado (um
bug no core quebraria os dois deploys ao mesmo tempo).

## Códigos VIP — leia com atenção

Os códigos VIP **não ficam mais escritos no código**. Eles são lidos de
segredo na hora de iniciar o app, nesta ordem:

1. Variável de ambiente `CODIGOS_VIP`
2. `st.secrets` (`CODIGOS_VIP`)

Formato: códigos separados por vírgula, por exemplo
`CODIGOS_VIP = "VIP-AAAA, VIP-BBBB"`. Também aceita uma lista no
`secrets.toml`.

Se nada estiver configurado, o acesso VIP fica **bloqueado**
(não libera por padrão).

### No Streamlit Cloud

1. Abra o app no Streamlit Cloud → **Settings → Secrets**.
2. Adicione:
   ```toml
   CODIGOS_VIP = "SEU-CODIGO-1, SEU-CODIGO-2"
   ```
3. Salve e reinicie o app.

### Localmente

Crie `.streamlit/secrets.toml` (ele está no `.gitignore`, não é commitado):

```toml
CODIGOS_VIP = "SEU-CODIGO-1, SEU-CODIGO-2"
```

## Aviso sobre os códigos antigos

Os códigos que estavam escritos no `app.py`
(`EVOLUTION`, `RAUL2026`, `EVO001`, `EVO002`, `EVO003`, `VIP001`)
estão **inválidos** e foram removidos do código. Eles continuam visíveis
no histórico do Git (o histórico não foi reescrito). Configure códigos
novos como segredo, conforme acima.

## Arquivos

- `app.py` — app Streamlit (PDF em fpdf2 + fonte DejaVu, com acentos; gráfico em `BytesIO`).
- `requirements.txt` — dependências.
- `requirements-dev.txt` — só para testes (pytest).
- `tests/` — suíte pytest do motor (ver seção Testes).
