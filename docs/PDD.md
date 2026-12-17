# PDD: Processamento automatizado de NF-e

## 1. Objetivo
Automatizar o download, a validação e o registro de notas fiscais recebidas no portal de fornecedores.

## 2. Processo atual (AS-IS)
1. Acessar o portal com usuário e senha
2. Abrir a listagem de notas do dia
3. Baixar o XML de cada nota
4. Conferir CNPJ, chave de acesso e valores
5. Digitar os dados no controle interno
6. Arquivar o XML em pasta
- Volume estimado: 50 notas/dia
- Tempo médio manual: ~5 min/nota (premissa)
- Principais erros humanos: digitação, nota duplicada, esquecimento

## 3. Processo automatizado (TO-BE)
<<<<<<< HEAD
Dispatcher → Fila → Performer → Reporter (descrever cada etapa)
=======
Dispatcher → Fila → Performer → Reporter 
(Descreva o processo de maneira simples como funciona cada etapa) 
>>>>>>> feature/documentacao

## 4. Entradas e saídas
| Entrada | Saída |
|---|---|
| Portal de fornecedores | Notas gravadas no banco |
| Credenciais (.env) | XMLs organizados (processed/error) |
|  | Relatório Excel de execução |

## 5. Regras de negócio
(Liste as 6 validações: chave 44 dígitos, CNPJ, soma dos itens, duplicidade, campos obrigatórios, limite de valor)

## 6. Tratamento de exceções
| Tipo | Exemplo | Ação |
|---|---|---|
| Negócio | CNPJ inválido | Marca e segue, sem retry |
| Sistema | Portal fora do ar | Retry até 3x com backoff |

## 7. Critérios de sucesso
- 100% das notas válidas processadas sem intervenção
- Nenhuma duplicidade no banco
- Tempo por nota < 10 s
- Relatório gerado ao final de cada execução

## 8. Premissas e fora de escopo
- Portal fictício simula o real
- Fora do escopo: emissão de notas, integração com a SEFAZ