import os
import glob
from datetime import datetime

BASE_XML_DIR = r"P:\7-DIN\7.1 INVESTIMENTOS\7.1.3 FUNDOS E ATIVOS DE INVESTIMENTOS\7.1.3.1 CARTEIRAS DIÁRIAS"
BASE_ERP_DIR = r"P:\7-DIN\7.1 INVESTIMENTOS\7.1.14 COTAS\Patrimônio Cota  - Plano e Perfil"

MESES_PT = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril",
    5: "maio", 6: "junho", 7: "julho", 8: "agosto",
    9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro",
}


def buscar_arquivos_por_data(data_str: str) -> tuple[list[str], str | None, str]:
    """
    Recebe data em 'DD/MM/AAAA' (ou 'DDMMAAAA') e retorna:
    - lista de caminhos dos XMLs encontrados
    - caminho do PDF do ERP (se existir na mesma data)
    - mensagem de status/erro
    """
    limpa = data_str.strip().replace("-", "/").replace(".", "/")
    fmt = "%d/%m/%Y" if "/" in limpa else "%d%m%Y"

    try:
        dt = datetime.strptime(limpa, fmt)
    except ValueError:
        return [], None, "Data inválida. Digite no formato DD/MM/AAAA (ex: 03/12/2026)."

    ano = f"{dt.year:04d}"
    mes_num = f"{dt.month:02d}"
    mes_nome = MESES_PT[dt.month]
    dia = f"{dt.day:02d}"
    ymd = dt.strftime("%Y%m%d")

    # 1. Caminho dos XMLs: ...\aaaa\mm - mes\dd\pos
    pasta_xml = os.path.join(BASE_XML_DIR, ano, f"{mes_num} - {mes_nome}", dia, "pos")
    xml_paths = []
    if os.path.isdir(pasta_xml):
        xml_paths = sorted(
            glob.glob(os.path.join(pasta_xml, "*.xml"))
            + glob.glob(os.path.join(pasta_xml, "*.XML"))
        )
        # Remove duplicatas caso Windows retorne nos dois globs (case-insensitive)
        xml_paths = sorted(list(dict.fromkeys(xml_paths)))

    # 2. Caminho do PDF do ERP: ...\aaaa\mm\Patrimônio Cota por Plano-Perfil-Submassa aaaammdd.pdf
    erp_pdf = os.path.join(
        BASE_ERP_DIR,
        ano,
        mes_num,
        f"Patrimônio Cota por Plano-Perfil-Submassa {ymd}.pdf",
    )
    erp_path = erp_pdf if os.path.isfile(erp_pdf) else None

    if not xml_paths:
        return [], erp_path, f"Nenhum XML encontrado em:\n`{pasta_xml}`"

    msg = f"✅ {len(xml_paths)} XML(s) carregado(s) da rede."
    if erp_path:
        msg += " PDF do ERP encontrado automaticamente."
    else:
        msg += " (PDF do ERP não encontrado para essa data — você pode subir manualmente)."

    return xml_paths, erp_path, msg