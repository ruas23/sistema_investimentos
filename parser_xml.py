import xml.etree.ElementTree as ET
import pandas as pd

COLS_POS = [
    "codcart", "plano_xml", "dtposicao", "tipo_xml", "isin",
    "chave_ativo", "quantidade", "pu", "financeiro", "cupom", "dtvencimento",
]
COLS_HDR = [
    "codcart", "plano_xml", "dtposicao", "patliq",
    "valorativos", "valorreceber", "valorpagar",
]


def _get_text(elem, tag, default=""):
    node = elem.find(tag)
    return node.text.strip() if node is not None and node.text else default


def _get_float(elem, tag, default=0.0):
    val = _get_text(elem, tag, "")
    try:
        return float(val)
    except ValueError:
        return default


def parse_anbima_xmls(uploaded_files) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Lê arquivos XML (padrão ANBIMA 4.01) de planos (<carteira>)."""
    posicoes = []
    headers = []

    for file in uploaded_files:
        try:
            if hasattr(file, "seek"):
                file.seek(0)
            tree = ET.parse(file)
            root = tree.getroot()
        except Exception:
            continue

        carteira = root.find("carteira")
        if carteira is None:
            continue

        header = carteira.find("header")
        if header is None:
            continue

        codcart = _get_text(header, "codcart")
        nome_plano = _get_text(header, "nome")
        dtposicao = _get_text(header, "dtposicao")
        patliq = _get_float(header, "patliq")

        headers.append({
            "codcart": codcart,
            "plano_xml": nome_plano,
            "dtposicao": pd.to_datetime(dtposicao, format="%Y%m%d", errors="coerce"),
            "patliq": patliq,
            "valorativos": _get_float(header, "valorativos"),
            "valorreceber": _get_float(header, "valorreceber"),
            "valorpagar": _get_float(header, "valorpagar"),
        })

        # 1. Títulos Públicos (NTN-B / RF ALM)
        for tit in carteira.findall("titpublico"):
            isin = _get_text(tit, "isin")
            qtd = _get_float(tit, "qtdisponivel") + _get_float(tit, "qtgarantia")
            pu = _get_float(tit, "puposicao")
            fin = _get_float(tit, "valorfindisp") + _get_float(tit, "valorfinemgar")
            cupom = _get_float(tit, "coupom")
            venc = _get_text(tit, "dtvencimento")

            posicoes.append({
                "codcart": codcart,
                "plano_xml": nome_plano,
                "dtposicao": dtposicao,
                "tipo_xml": "Título Público",
                "isin": isin,
                "chave_ativo": f"{isin} {str(cupom).replace('.', ',')}",
                "quantidade": qtd,
                "pu": pu,
                "financeiro": fin,
                "cupom": cupom,
                "dtvencimento": venc,
            })

        # 2. Cotas de Fundos
        for cota in carteira.findall("cotas"):
            isin = _get_text(cota, "isin")
            qtd = _get_float(cota, "qtdisponivel") + _get_float(cota, "qtgarantia")
            pu = _get_float(cota, "puposicao")
            fin = qtd * pu

            posicoes.append({
                "codcart": codcart,
                "plano_xml": nome_plano,
                "dtposicao": dtposicao,
                "tipo_xml": "Cota de Fundo",
                "isin": isin,
                "chave_ativo": isin,
                "quantidade": qtd,
                "pu": pu,
                "financeiro": fin,
                "cupom": 0.0,
                "dtvencimento": "",
            })

    df_pos = pd.DataFrame(posicoes, columns=COLS_POS)
    df_hdr = pd.DataFrame(headers, columns=COLS_HDR)
    return df_pos, df_hdr