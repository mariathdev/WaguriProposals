"""Gera uma proposta local em Word e HTML a partir de um arquivo JSON."""
import argparse
import base64
import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path

from docx import Document
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
MARK = ROOT / "docs/images/waguri-mark.png"


def moeda(valor):
    return ("R$ {:,.2f}".format(valor)).translate(str.maketrans(",.", ".,"))


def preparar(dados):
    def texto(obj, chave):
        valor = obj[chave]
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"Preencha {chave}.")
        return valor.strip()

    info = {k: texto(dados, k) for k in ("empresa", "cliente", "referencia", "projeto", "prazo", "validade")}
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", info["referencia"]):
        raise ValueError("Use letras, números, hífen ou sublinhado na referência.")
    linhas = []
    total = Decimal(0)
    for item in dados["itens"]:
        qtd = item["quantidade"]
        valor = Decimal(str(item["valor"]))
        if type(qtd) is not int or not 1 <= qtd <= 999999:
            raise ValueError("Informe uma quantidade inteira e positiva.")
        if not valor.is_finite() or not 0 <= valor < 10**12 or valor != valor.quantize(Decimal(".01")):
            raise ValueError("Use um preço positivo com até duas casas decimais.")
        linhas.append((texto(item, "descricao"), str(qtd), moeda(valor), moeda(qtd * valor)))
        total += qtd * valor
    if not linhas:
        raise ValueError("Inclua pelo menos um item.")
    return info, linhas, moeda(total)


def gerar(dados, destino):
    info, linhas, total = preparar(dados)
    destino.mkdir(parents=True, exist_ok=True)
    base = destino / info["referencia"]
    word, pagina = base.with_suffix(".docx"), base.with_suffix(".html")
    if word.exists() or pagina.exists():
        raise FileExistsError("Referência já usada. Escolha outra para preservar a proposta anterior.")
    cabecalho = ("Serviço", "Qtd.", "Unitário", "Subtotal")
    resumo = [("Cliente", info["cliente"]), ("Prazo", info["prazo"]), ("Validade", info["validade"])]
    ref = f'Proposta {info["referencia"]}  ·  {date.today():%d/%m/%Y}'
    waguri = info["empresa"].casefold() == "waguri"
    doc = Document()
    normal = doc.styles["Normal"].font
    normal.name, normal.size = "Calibri", Pt(11)
    normal.color.rgb = RGBColor.from_string("202020")
    marca = doc.add_paragraph()
    if waguri:
        marca.add_run().add_picture(str(MARK), width=Cm(.55))
    marca.add_run("  " + info["empresa"]).bold = True
    doc.add_paragraph(ref)
    doc.add_paragraph().add_run(info["projeto"]).font.size = Pt(23)
    for nome, valor in resumo:
        doc.add_paragraph().add_run(nome + "    ").bold = True
        doc.paragraphs[-1].add_run(valor)
    tabela = doc.add_table(rows=0, cols=4)
    tabela.autofit = False
    for col, largura in zip(tabela.columns, (6.5, 1.4, 3.6, 3.6)):
        col.width = Cm(largura)
    for i, linha in enumerate([cabecalho, *linhas]):
        for j, (cel, texto) in enumerate(zip(tabela.add_row().cells, linha)):
            p = cel.paragraphs[0]
            p.alignment = 2 if j else 0
            p.add_run(texto).bold = i == 0
    p = doc.add_paragraph()
    p.alignment = 2
    p.add_run("Total    " + total).bold = True
    credito = doc.sections[0].footer.paragraphs[0].add_run("Desenvolvido por waguri.dev")
    credito.font.color.rgb = RGBColor.from_string("727272")
    credito.font.size = Pt(9)
    logo = '<img alt="" src="data:image/png;base64,' + base64.b64encode(MARK.read_bytes()).decode() + '">' if waguri else ""
    campos = "".join(f"<div><small>{k}</small>{escape(v)}</div>" for k, v in resumo)
    conteudo = "".join("<tr>" + "".join(f"<td>{escape(v)}</td>" for v in linha) + "</tr>" for linha in linhas)
    colunas = "".join(f"<th>{v}</th>" for v in cabecalho)
    html = f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(ref)}</title><style>
*{{box-sizing:border-box}}body{{margin:auto;max-width:900px;padding:6vw 5%;font:16px/1.5 system-ui;color:#202020}}
header,b,footer,section{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}}
img{{width:28px}}small,th,a{{color:#666;font-weight:400}}small{{display:block}}h1{{font-size:clamp(26px,4vw,38px);letter-spacing:-.04em;font-weight:550;margin:50px 0 22px}}
table{{width:100%;border-collapse:collapse;margin:40px 0 22px}}td,th{{text-align:right;border-bottom:1px solid #ddd;padding:14px 0 14px 10px}}
td:first-child,th:first-child{{text-align:left;padding-left:0}}footer{{font-size:22px}}a{{display:block;text-align:right;font-size:12px;margin-top:60px;text-decoration:none}}
@media(max-width:600px){{table{{font-size:13px}}td:nth-child(3),th:nth-child(3){{display:none}}}}
</style><header><b>{logo}{escape(info['empresa'])}</b><small>{escape(ref)}</small></header>
<h1>{escape(info['projeto'])}</h1><section>{campos}</section>
<table><thead><tr>{colunas}</tr></thead><tbody>{conteudo}</tbody></table>
<footer>Total <strong>{total}</strong></footer><a href="https://waguri.dev/">Desenvolvido por waguri.dev</a></html>"""
    doc.save(word)
    pagina.write_text(html, encoding="utf-8")
    return word, pagina


def main():
    cli = argparse.ArgumentParser(description="Waguri Proposals")
    cli.add_argument("arquivo", nargs="?", type=Path)
    cli.add_argument("--saida", type=Path, default=Path("saida"))
    args = cli.parse_args()
    try:
        arquivo = args.arquivo or ROOT / "exemplo.json"
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        print("Waguri Proposals", *gerar(dados, args.saida), sep="\n")
    except (OSError, ValueError, KeyError, TypeError, InvalidOperation) as erro:
        cli.error(str(erro))


if __name__ == "__main__":
    main()
