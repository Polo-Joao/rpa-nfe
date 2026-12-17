"""Gera notas fiscais de teste (layout NF-e simplificado) com defeitos intencionais.

Uso:
    python mock_portal/gerar_notas.py            # 50 notas, seed 42
    python mock_portal/gerar_notas.py --seed 7

Saída:
    mock_portal/notas/nota_001.xml ...
    mock_portal/gabarito.json  (resultado esperado de cada arquivo)
"""
import argparse
import json
import random
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

NS = "http://www.portalfiscal.inf.br/nfe"
BASE = Path(__file__).parent
PASTA_NOTAS = BASE / "notas"

# Distribuição planejada (soma = 50)
PLANO = {
    "VALIDA": 35,
    "CNPJ_INVALIDO": 4,
    "TOTAL_DIVERGENTE": 3,
    "DUPLICADA": 3,
    "XML_CORROMPIDO": 2,
    "CAMPO_FALTANDO": 3,
}

FORNECEDORES = [
    "Alfa Papelaria", "Beta Informatica", "Gama Alimentos", "Delta Moveis",
    "Epsilon Limpeza", "Zeta Embalagens", "Eta Ferragens", "Teta Graficos",
    "Iota Quimica", "Kappa Eletronicos", "Lambda Transportes", "Mi Suprimentos",
]
PRODUTOS = [
    ("Papel A4 resma", 24.90), ("Toner preto", 189.00), ("Caneta azul cx", 32.50),
    ("Cadeira ergonomica", 649.00), ("Mouse optico", 45.90), ("Teclado USB", 79.90),
    ("Cabo HDMI 2m", 39.90), ("Monitor 24pol", 899.00), ("Pasta suspensa cx", 58.00),
    ("Cafe 500g", 21.50), ("Detergente 5L", 27.80), ("Fita adesiva", 6.90),
]


# ---------- Dígitos verificadores (reaproveite em src/performer/validators.py) ----------
def _dv_cnpj(base: str) -> str:
    def calc(digs: str, pesos: list[int]) -> int:
        r = sum(int(d) * p for d, p in zip(digs, pesos)) % 11
        return 0 if r < 2 else 11 - r

    d1 = calc(base, [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    d2 = calc(base + str(d1), [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    return f"{d1}{d2}"


def gerar_cnpj(rng: random.Random) -> str:
    base = "".join(str(rng.randint(0, 9)) for _ in range(8)) + "0001"
    return base + _dv_cnpj(base)


def cnpj_valido(cnpj: str) -> bool:
    return len(cnpj) == 14 and cnpj.isdigit() and cnpj[12:] == _dv_cnpj(cnpj[:12])


def estragar_cnpj(cnpj: str) -> str:
    """Troca o último dígito, quebrando o dígito verificador."""
    ultimo = (int(cnpj[-1]) + 1) % 10
    return cnpj[:-1] + str(ultimo)


def _dv_chave(chave43: str) -> str:
    peso, soma = 2, 0
    for d in reversed(chave43):
        soma += int(d) * peso
        peso = 2 if peso == 9 else peso + 1
    resto = soma % 11
    return "0" if resto in (0, 1) else str(11 - resto)


def chave_valida(chave: str) -> bool:
    return len(chave) == 44 and chave.isdigit() and chave[-1] == _dv_chave(chave[:43])


def gerar_chave(rng: random.Random, cnpj_emit: str, n_nf: int, data: datetime) -> str:
    corpo = (
        "35"                       # cUF (SP)
        + data.strftime("%y%m")    # AAMM
        + cnpj_emit                # CNPJ do emitente
        + "55"                     # modelo
        + "001"                    # série
        + f"{n_nf:09d}"            # número da NF
        + "1"                      # tpEmis
        + f"{rng.randint(0, 99999999):08d}"  # código numérico
    )
    return corpo + _dv_chave(corpo)


# ---------- Montagem do XML ----------
def montar_nota(rng, cnpj_dest, n_nf, forcar_cnpj_invalido=False):
    """Retorna um dict com os dados da nota (ainda sem defeitos de estrutura)."""
    data = datetime(2026, 12, 1) + timedelta(days=rng.randint(0, 12), hours=rng.randint(8, 18))
    cnpj_emit = gerar_cnpj(rng)
    chave = gerar_chave(rng, cnpj_emit, n_nf, data)  # chave sempre consistente com o CNPJ gerado
    if forcar_cnpj_invalido:
        cnpj_emit = estragar_cnpj(cnpj_emit)

    itens = []
    for i in range(rng.randint(1, 4)):
        nome, preco = rng.choice(PRODUTOS)
        qtd = rng.randint(1, 10)
        itens.append({
            "n": i + 1, "cod": f"P{rng.randint(100, 999)}", "desc": nome,
            "qtd": qtd, "unit": preco, "total": round(qtd * preco, 2),
        })
    return {
        "chave": chave, "n_nf": n_nf, "data": data.strftime("%Y-%m-%dT%H:%M:%S-03:00"),
        "emit_cnpj": cnpj_emit, "emit_nome": rng.choice(FORNECEDORES) + " Ltda",
        "dest_cnpj": cnpj_dest, "dest_nome": "Empresa Cliente S.A.",
        "itens": itens, "v_nf": round(sum(i["total"] for i in itens), 2),
    }


def para_xml(n, sem_emit_cnpj=False, sem_dest=False, sem_itens=False) -> str:
    emit_cnpj = "" if sem_emit_cnpj else f"<CNPJ>{n['emit_cnpj']}</CNPJ>"
    dest = "" if sem_dest else (
        f"<dest><CNPJ>{n['dest_cnpj']}</CNPJ><xNome>{escape(n['dest_nome'])}</xNome></dest>"
    )
    dets = "" if sem_itens else "".join(
        f'<det nItem="{i["n"]}"><prod><cProd>{i["cod"]}</cProd><xProd>{escape(i["desc"])}</xProd>'
        f'<qCom>{i["qtd"]:.4f}</qCom><vUnCom>{i["unit"]:.2f}</vUnCom><vProd>{i["total"]:.2f}</vProd>'
        f"</prod></det>"
        for i in n["itens"]
    )
    v_prod = f"{sum(i['total'] for i in n['itens']):.2f}"
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<NFe xmlns="{NS}"><infNFe Id="NFe{n["chave"]}" versao="4.00">'
        f'<ide><cUF>35</cUF><mod>55</mod><serie>1</serie><nNF>{n["n_nf"]}</nNF>'
        f'<dhEmi>{n["data"]}</dhEmi></ide>'
        f'<emit>{emit_cnpj}<xNome>{escape(n["emit_nome"])}</xNome></emit>'
        f"{dest}{dets}"
        f'<total><ICMSTot><vProd>{v_prod}</vProd><vNF>{n["v_nf"]:.2f}</vNF></ICMSTot></total>'
        "</infNFe></NFe>\n"
    )


# ---------- Orquestração ----------
def gerar(seed: int):
    rng = random.Random(seed)
    cnpj_dest = gerar_cnpj(rng)
    contador_nf = [1000]

    def proxima():
        contador_nf[0] += 1
        return contador_nf[0]

    itens = []  # cada item: dict(xml, chave, esperado, motivo, tipo)

    def add(tipo, xml, chave, esperado, motivo):
        itens.append({"tipo": tipo, "xml": xml, "chave": chave, "esperado": esperado, "motivo": motivo})

    validas = []
    for _ in range(PLANO["VALIDA"]):
        n = montar_nota(rng, cnpj_dest, proxima())
        validas.append(n)
        add("VALIDA", para_xml(n), n["chave"], "CONCLUIDO", "")

    for _ in range(PLANO["CNPJ_INVALIDO"]):
        n = montar_nota(rng, cnpj_dest, proxima(), forcar_cnpj_invalido=True)
        add("CNPJ_INVALIDO", para_xml(n), n["chave"], "EXCECAO_NEGOCIO", "CNPJ do emitente inválido")

    for _ in range(PLANO["TOTAL_DIVERGENTE"]):
        n = montar_nota(rng, cnpj_dest, proxima())
        n["v_nf"] = round(n["v_nf"] + rng.randint(5, 50), 2)
        add("TOTAL_DIVERGENTE", para_xml(n), n["chave"], "EXCECAO_NEGOCIO", "Soma dos itens diferente de vNF")

    defeitos = [
        ("sem_emit_cnpj", "Emitente sem CNPJ"),
        ("sem_dest", "Destinatário ausente"),
        ("sem_itens", "Nota sem itens"),
    ]
    for kw, motivo in defeitos[: PLANO["CAMPO_FALTANDO"]]:
        n = montar_nota(rng, cnpj_dest, proxima())
        add("CAMPO_FALTANDO", para_xml(n, **{kw: True}), n["chave"], "EXCECAO_NEGOCIO", motivo)

    for _ in range(PLANO["XML_CORROMPIDO"]):
        n = montar_nota(rng, cnpj_dest, proxima())
        xml = para_xml(n)
        add("XML_CORROMPIDO", xml[: int(len(xml) * 0.6)], n["chave"], "EXCECAO_NEGOCIO", "XML malformado")

    # embaralha tudo e depois insere as duplicadas SEMPRE depois do original
    rng.shuffle(itens)
    for original in rng.sample(validas, PLANO["DUPLICADA"]):
        pos_orig = next(i for i, it in enumerate(itens) if it["chave"] == original["chave"] and it["tipo"] == "VALIDA")
        pos = rng.randint(pos_orig + 1, len(itens))
        itens.insert(pos, {
            "tipo": "DUPLICADA", "xml": para_xml(original), "chave": original["chave"],
            "esperado": "EXCECAO_NEGOCIO", "motivo": "Nota duplicada (chave já processada)",
        })

    # grava arquivos
    if PASTA_NOTAS.exists():
        shutil.rmtree(PASTA_NOTAS)
    PASTA_NOTAS.mkdir(parents=True)

    gabarito = []
    for i, it in enumerate(itens, start=1):
        nome = f"nota_{i:03d}.xml"
        (PASTA_NOTAS / nome).write_text(it["xml"], encoding="utf-8")
        gabarito.append({
            "ordem": i, "arquivo": nome, "chave": it["chave"], "tipo": it["tipo"],
            "esperado": it["esperado"], "motivo": it["motivo"],
        })

    resumo = {
        "total": len(gabarito),
        "esperado_concluido": sum(g["esperado"] == "CONCLUIDO" for g in gabarito),
        "esperado_excecao_negocio": sum(g["esperado"] == "EXCECAO_NEGOCIO" for g in gabarito),
        "por_tipo": {t: sum(g["tipo"] == t for g in gabarito) for t in PLANO},
        "cnpj_destinatario": cnpj_dest,
    }
    (BASE / "gabarito.json").write_text(
        json.dumps({"resumo": resumo, "notas": gabarito}, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return resumo


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    r = gerar(args.seed)
    print(f"{r['total']} notas geradas em {PASTA_NOTAS}")
    print(f"Esperado: {r['esperado_concluido']} concluídas, {r['esperado_excecao_negocio']} exceções de negócio")
    for t, q in r["por_tipo"].items():
        print(f"  {t:<18} {q}")
