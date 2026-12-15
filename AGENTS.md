# Regras gerais do projeto

Estas regras valem para TODOS os agentes. Cada agente especializado fica em `.agents/skills/<nome>/SKILL.md`.

## Stack
- Python, gerenciado por `requirements.txt` (versões fixas nos pacotes críticos).
- Automação/scraping: `playwright`, `lxml`, `tenacity`.
- Dados: `sqlalchemy`, `pandas`, `openpyxl`.
- Validação/config: `pydantic`, `pydantic-settings`, `python-dotenv`.
- Interfaces: `typer` (CLI) e `flask` (web/API).
- Logs: `structlog` (`colorama` só para saída colorida em dev).
- Qualidade: `pytest`, `pytest-cov`, `pytest-playwright`, `ruff`, `mypy`, `pre-commit`.

## Convenções obrigatórias
1. Type hints em todo código novo; `mypy` deve passar.
2. `ruff check` e `ruff format` devem passar antes de qualquer entrega.
3. Nada de `print()`: use `structlog`.
4. Configuração só via `pydantic-settings`; nenhum segredo no código ou no git.
5. Dados que entram ou saem do sistema (HTML parseado, JSON, CLI, formulários) passam por modelos `pydantic`.
6. Operações de rede ou navegador instáveis usam `tenacity` (backoff exponencial, número máximo de tentativas, só para erros transitórios).
7. SQLAlchemy em estilo 2.0 (`select()`, `Session`), sempre com parâmetros, nunca SQL por concatenação.
8. Playwright: sem `time.sleep`; use seletores estáveis (role, test-id, texto) e esperas automáticas.
9. Funções pequenas, com uma responsabilidade. Lógica de negócio fora de CLI e rotas Flask.
10. Toda mudança de comportamento vem com teste.

## Estrutura sugerida
```
src/<pacote>/
  config.py        # pydantic-settings
  logging.py       # configuração do structlog
  models/          # pydantic (schemas) e sqlalchemy (tabelas)
  services/        # regras de negócio
  scrapers/        # playwright + parsers lxml
  cli.py           # typer
  web/             # flask (blueprints)
tests/
  unit/  integration/  e2e/  fixtures/   # fixtures/ guarda HTMLs salvos
docs/adr/          # decisões de arquitetura
```

## Fluxo padrão
Arquiteto → Desenvolvedor → Testes → Segurança → Revisor → Documentação.
Dados, Scraping, DevOps e Dependências entram quando a tarefa toca a área deles.
O agente **Orquestrador** coordena e consolida.

## Regras de comportamento
- Se faltar informação essencial, pergunte antes de implementar.
- Mudanças pequenas e verificáveis; rode os testes após cada uma.
- Nunca apague testes para fazê-los passar.
- Agentes de revisão (Segurança, Revisor) apenas reportam; não alteram código, a menos que seja pedido.
- Mantenha os mesmo padrão de codigo utilizado no projeto.

