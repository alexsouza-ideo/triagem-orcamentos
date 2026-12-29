"""Triagem de pedidos de orçamento.

Lê um CSV, separa o que está incompleto ou repetido, ordena por prioridade e
grava um relatório com um rascunho de resposta para cada pedido.
Não envia nada e não usa internet.
"""

import argparse
import csv
import sys
import unicodedata
from datetime import date
from pathlib import Path

COLUNAS = ("data", "nome", "contato", "negocio", "mensagem")

REGRAS = (
    (3, "tem prazo ou pressa", ("urgente", "prazo", "ate dia", "essa semana", "este mes")),
    (2, "pergunta sobre valor", ("quanto custa", "orcamento", "preco", "valor")),
    (1, "diz o que precisa", ("site", "automacao", "loja", "cardapio", "agendamento")),
)


def normalizar(texto):
    sem_acento = unicodedata.normalize("NFD", texto)
    return "".join(c for c in sem_acento if unicodedata.category(c) != "Mn").lower().strip()


def ler_pedidos(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        faltando = [c for c in COLUNAS if c not in (leitor.fieldnames or [])]
        if faltando:
            raise ValueError("Faltam colunas no CSV: " + ", ".join(faltando))
        return [{c: (linha.get(c) or "").strip() for c in COLUNAS} for linha in leitor]


def pontuar(pedido):
    mensagem = normalizar(pedido["mensagem"])
    pontos, motivos = 0, []
    for peso, motivo, termos in REGRAS:
        if any(termo in mensagem for termo in termos):
            pontos += peso
            motivos.append(motivo)
    return pontos, motivos


def data_iso(texto):
    try:
        return date.fromisoformat(texto)
    except ValueError:
        return None


def triar(pedidos):
    validos, incompletos, repetidos = [], [], []
    vistos = set()
    for pedido in sorted(pedidos, key=lambda p: data_iso(p["data"]) or date.max):
        if not (pedido["contato"] and pedido["mensagem"] and data_iso(pedido["data"])):
            incompletos.append(pedido)
            continue
        chave = (normalizar(pedido["contato"]), normalizar(pedido["mensagem"]))
        if chave in vistos:
            repetidos.append(pedido)
            continue
        vistos.add(chave)
        pontos, motivos = pontuar(pedido)
        validos.append({**pedido, "pontos": pontos, "motivos": motivos})
    validos.sort(key=lambda p: (-p["pontos"], p["data"]))
    return validos, incompletos, repetidos


def rascunho(pedido):
    saudacao = f"Oi, {pedido['nome'].split()[0]}!" if pedido["nome"] else "Oi!"
    negocio = f" Vi que é para {pedido['negocio']}." if pedido["negocio"] else ""
    return (
        f"{saudacao} Recebi a sua mensagem.{negocio} "
        "Para montar o orçamento, me conta: o que os seus clientes precisam conseguir "
        "fazer por ali? E existe uma data para ficar pronto?"
    )


def limpar(texto):
    """Impede que o conteúdo do CSV quebre ou injete marcação no relatório."""
    texto = " ".join(texto.split())
    for antigo, novo in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;")):
        texto = texto.replace(antigo, novo)
    for caractere in "\\`*_[]|":
        texto = texto.replace(caractere, "\\" + caractere)
    return texto


def relatorio(validos, incompletos, repetidos):
    linhas = [
        "# Pedidos de orçamento",
        "",
        f"Para responder: {len(validos)}. Incompletos: {len(incompletos)}. Repetidos: {len(repetidos)}.",
    ]
    for posicao, pedido in enumerate(validos, start=1):
        motivos = ", ".join(pedido["motivos"]) or "sem sinais de prioridade"
        linhas += [
            "",
            f"## {posicao}. {limpar(pedido['nome'] or pedido['contato'])}",
            "",
            f"- Contato: {limpar(pedido['contato'])}",
            f"- Recebido em: {limpar(pedido['data'])}",
            f"- Prioridade: {pedido['pontos']} ({motivos})",
            f"- Mensagem: {limpar(pedido['mensagem'])}",
            "",
            f"> {limpar(rascunho(pedido))}",
        ]
    if incompletos:
        linhas += ["", "## Faltam dados", ""]
        linhas += [f"- {limpar(p['nome'] or p['contato'] or 'sem nome')}" for p in incompletos]
    return "\n".join(linhas) + "\n"


def main(argumentos=None):
    analisador = argparse.ArgumentParser(description="Triagem de pedidos de orçamento.")
    analisador.add_argument("csv", type=Path, help="arquivo com os pedidos")
    analisador.add_argument("-o", "--saida", type=Path, default=Path("relatorio.md"))
    opcoes = analisador.parse_args(argumentos)
    if opcoes.saida.resolve() == opcoes.csv.resolve():
        print("A saída não pode ser o próprio CSV.", file=sys.stderr)
        return 1
    try:
        pedidos = ler_pedidos(opcoes.csv)
        opcoes.saida.write_text(relatorio(*triar(pedidos)), encoding="utf-8")
    except (OSError, ValueError, csv.Error) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    print(f"Relatório salvo em {opcoes.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
