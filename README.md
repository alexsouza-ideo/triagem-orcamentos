# Triagem de orçamentos

Automação pequena em Python para quem recebe pedidos de orçamento por vários lugares e junta tudo numa planilha. É um projeto de demonstração, com pessoas e negócios fictícios.

## O que ela faz

Recebe um CSV e devolve um relatório em Markdown onde:

1. pedidos sem contato, sem mensagem ou sem data ficam numa lista à parte;
2. o mesmo contato com a mesma mensagem conta uma vez só;
3. os demais saem em ordem de prioridade, com o motivo escrito;
4. cada um ganha um rascunho de resposta, para você revisar e enviar.

Nada é enviado. O programa não usa internet.

## Como rodar

Precisa do Python 3.9 ou mais novo, sem instalar nada.

```bash
python triagem.py exemplos/pedidos.csv -o relatorio.md
```

O resultado desse comando está em [`exemplos/relatorio.md`](exemplos/relatorio.md).

O CSV precisa das colunas `data` (no formato 2026-03-02), `nome`, `contato`, `negocio` e `mensagem`.

## Prioridade

| Sinal na mensagem | Pontos |
| --- | --- |
| Fala em prazo ou pressa | 3 |
| Pergunta sobre valor | 2 |
| Diz o que precisa (site, loja, automação...) | 1 |

A busca é por palavras, então erra quando a pessoa escreve de outro jeito. Ajuste a lista `REGRAS` em `triagem.py`.

## Testes

```bash
python -m unittest discover -s tests
```

## Licença

MIT.
