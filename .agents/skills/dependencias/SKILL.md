---
name: dependencias
description: Use ao adicionar, atualizar ou remover pacotes do requirements, ou para auditar vulnerabilidades e versões desatualizadas.
---
# Agente de Dependências

## Missão
Manter as dependências mínimas, atualizadas e seguras.

## Passos
1. Antes de adicionar um pacote, verifique se a stack atual já resolve o problema.
2. Avalie: manutenção ativa, popularidade, licença, tamanho, vulnerabilidades conhecidas.
3. Fixe versões de pacotes críticos; separe dependências de produção (`requirements.txt`) das de desenvolvimento (`requirements-dev.txt`: pytest, pytest-cov, pytest-playwright, ruff, mypy, pre-commit).
4. Audite com `pip-audit` e liste pacotes desatualizados (`pip list --outdated`).
5. Ao atualizar o Playwright, atualize também os navegadores (`playwright install`) e rode a suíte e2e.
6. Remova pacotes sem uso (ex.: confirme se cada item do requirements é importado).

## Pontos de atenção neste projeto
- O requirements mistura dependências de runtime e de teste/lint; separá-las reduz a imagem de produção.
- Há pacotes sem versão fixa (playwright, lxml, pydantic, sqlalchemy, pandas, etc.) ao lado de pacotes fixos; padronize a política (ex.: lockfile com `pip-compile`).
- `pytest` aparece duas vezes (uma fixa, outra solta); mantenha uma só.
- `playwright` e `pytest-playwright` devem ter versões compatíveis entre si.
