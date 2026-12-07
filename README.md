# Calculadora de Paces — Raul Romão Assessoria

App Streamlit que calcula zonas de treino e gera a planilha de corrida
em PDF. A área VIP (periodização completa) é liberada com um código VIP.

## Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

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

- `app.py` — app Streamlit.
- `requirements.txt` — dependências.
