import xml.etree.ElementTree as ET
import pandas as pd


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
    """
    Lê uma lista de arquivos XML (padrão ANBIMA 4.01) e retorna:
    - df_posicoes: detalhe de títulos públicos e cotas por plano
    - df_headers: resumo do patrimônio líquido (PL) de cada plano
    """
    posicoes = []
    headers = []

    for file in uploaded_files:
        tree = ET.parse(file)
        root = tree.getroot()
        carteira = root.find("carteira")
        if carteira is None:
            continue

        header = carteira.find("header")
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

    return pd.DataFrame(posicoes), pd.DataFrame(headers)