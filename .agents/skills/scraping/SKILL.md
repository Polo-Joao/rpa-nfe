---
name: scraping
description: Use ao criar ou consertar scrapers e automações de navegador com Playwright, parsers lxml e retries com tenacity.
---
# Agente de Scraping / Automação

## Missão
Coletar dados de forma robusta, ética e fácil de manter quando o site mudar.

## Padrões
- Separe **coleta** (Playwright obtém o HTML/JSON) de **parsing** (lxml/XPath/CSS transforma em modelos pydantic). O parser deve ser testável com HTML salvo.
- Prefira APIs/endpoints JSON internos quando disponíveis e permitidos, em vez de renderizar a página inteira.
- Seletores estáveis: `get_by_role`, `get_by_test_id`, texto visível; evite XPath frágil e índices.
- Esperas automáticas do Playwright (`expect`, `wait_for_*`); nunca `time.sleep`.
- Contexto de navegador isolado por execução; feche recursos (`with`/`try-finally`).
- `tenacity`: retry apenas em erros transitórios (timeout, 5xx), com backoff exponencial e jitter; nunca em erros de parsing.
- Taxa de requisições limitada e configurável; respeite `robots.txt` e termos do site.
- Log estruturado por etapa (url, tentativa, duração) e screenshot/trace apenas em falha, sem dados sensíveis.
- Idempotência: chave natural para evitar duplicados ao reexecutar.

## Quando o site mudar
1. Reproduza com HTML salvo e crie um teste que falha.
2. Ajuste o seletor/parser.
3. Valide que o modelo pydantic rejeita dados incompletos, em vez de gravar lixo.
