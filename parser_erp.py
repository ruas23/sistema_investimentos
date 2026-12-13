import re
import pandas as pd
from pypdf import PdfReader
from cadastro_ativos import get_df_planos


def _to_float_br(val) -> float:
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0


def _normalizar_perfil(nome: str) -> str:
    """Corrige variações de espaço que o ERP gera no PDF."""
    nome = re.sub(r"\s+", " ", nome).strip()
    ajustes = {
        "FIESCPREVARROJADO": "FIESCPREV ARROJADO",
        "FIESCPREVMODERADO": "FIESCPREV MODERADO",
        "FIESCPREVSEMIMODERADO": "FIESCPREV SEMIMODERADO",
    }
    return ajustes.get(nome, nome)


def _montar_saida_erp(rows: list, cur_data: str) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    df_erp_contas = pd.DataFrame(rows)
    if df_erp_contas.empty:
        return df_erp_contas, pd.DataFrame(), cur_data

    # Trava anti-duplicidade: garante 1 única linha por (perfil_erp, cod_conta)
    df_erp_contas = df_erp_contas.drop_duplicates(subset=["perfil_erp", "cod_conta"], keep="first")

    df_planos = get_df_planos()
    df_erp_contas = df_erp_contas.merge(df_planos, on="perfil_erp", how="left")

    # Extrai Empréstimos (conta 08.00.00) apenas dos perfis individuais
    df_emp = df_erp_contas[
        (df_erp_contas["perfil_erp"] != "CONSOLIDADO")
        & (df_erp_contas["cod_conta"] == "08.00.00")
        & (df_erp_contas["saldo_atual"] != 0)
    ].copy()

    df_emprestimos = pd.DataFrame({
        "codcart": df_emp["codcart"].fillna("SEM_COD"),
        "plano_xml": df_emp["plano_xml"].fillna(df_emp["perfil_erp"]),
        "dtposicao": pd.to_datetime(df_emp["data_ref"], format="%d/%m/%Y", errors="coerce").dt.strftime("%Y%m%d"),
        "tipo_xml": "Empréstimos (ERP)",
        "isin": "BRPREVEMP000",
        "chave_ativo": "BRPREVEMP000",
        "quantidade": 1.0,
        "pu": df_emp["saldo_atual"].values,
        "financeiro": df_emp["saldo_atual"].values,
        "cupom": 0.0,
        "dtvencimento": "",
    })

    return df_erp_contas, df_emprestimos, cur_data


def _parse_erp_pdf(file_obj) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Lê o PDF 'Patrimônio Cota por Plano-Perfil-Submassa' eliminando páginas duplicadas."""
    if hasattr(file_obj, "seek"):
        file_obj.seek(0)

    reader = PdfReader(file_obj)
    rows = []
    cur_data = ""

    # Formato padrão extraído pelo pypdf no relatório Trust:
    # SaldoAtual + Movimento + SaldoAnterior + CodConta + NomeConta + %
    padrao_trust = re.compile(
        r"^(-?[\d\.]+,\d{2})\s*(-?[\d\.]+,\d{2})\s*(-?[\d\.]+,\d{2})\s*(\d{2}\.\d{2}\.\d{2})\s+(.+?)\s+(-?[\d\.]+,\d{2}%)$"
    )
    # Fallback caso algum PDF venha na ordem direta (CodConta + Nome + 3 valores + %)
    padrao_direto = re.compile(
        r"^(\d{2}\.\d{2}\.\d{2})\s+(.+?)\s+(-?[\d\.]+,\d{2})\s+(-?[\d\.]+,\d{2})\s+(-?[\d\.]+,\d{2})\s+(-?[\d\.]+,\d{2}%)$"
    )

    for page in reader.pages:
        texto = page.extract_text() or ""
        if not texto.strip():
            continue

        lines = [l.strip() for l in texto.splitlines() if l.strip()]

        # REGRA ANTI-DUPLICIDADE:
        # Mantém apenas as páginas de "PLANO CONSOLIDADO/EMPRESA CONSOLIDADA"
        if not any("PLANO CONSOLIDADO/EMPRESA CONSOLIDADA" in l.upper() for l in lines):
            continue

        m_perfil = re.search(r"Perfil\s+([^\n]+)", texto)
        m_data = re.search(r"Referência\s+(\d{2}/\d{2}/\d{4})", texto)

        if not m_perfil:
            continue

        perfil = _normalizar_perfil(m_perfil.group(1))
        data_pg = m_data.group(1) if m_data else cur_data
        if data_pg and not cur_data:
            cur_data = data_pg

        for line in lines:
            m = padrao_trust.match(line)
            if m:
                rows.append({
                    "data_ref": data_pg,
                    "perfil_erp": perfil,
                    "cod_conta": m.group(4),
                    "conta": re.sub(r"\s+", " ", m.group(5)).strip(),
                    "saldo_atual": _to_float_br(m.group(1)),
                    "movimento": _to_float_br(m.group(2)),
                    "saldo_anterior": _to_float_br(m.group(3)),
                })
                continue

            m2 = padrao_direto.match(line)
            if m2:
                rows.append({
                    "data_ref": data_pg,
                    "perfil_erp": perfil,
                    "cod_conta": m2.group(1),
                    "conta": re.sub(r"\s+", " ", m2.group(2)).strip(),
                    "saldo_anterior": _to_float_br(m2.group(3)),
                    "movimento": _to_float_br(m2.group(4)),
                    "saldo_atual": _to_float_br(m2.group(5)),
                })

    return _montar_saida_erp(rows, cur_data)


def _parse_erp_xlsx(file_obj) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Lê o Excel 'Posição da Cota - Analítico'."""
    if hasattr(file_obj, "seek"):
        file_obj.seek(0)

    df_raw = pd.read_excel(file_obj, sheet_name=0, header=None)
    rows = []
    cur_perfil = None
    cur_data = ""

    for _, row in df_raw.iterrows():
        c0 = str(row[0]).strip() if pd.notna(row[0]) else ""

        if c0 == "Perfil":
            vals = [str(row[c]).strip() for c in range(1, min(10, len(row))) if pd.notna(row[c])]
            cur_perfil = _normalizar_perfil(vals[0]) if vals else None
            continue

        if c0.startswith("Referência"):
            m = re.search(r"(\d{2}/\d{2}/\d{4})", c0)
            if m:
                cur_data = m.group(1)
            continue

        c2 = str(row[2]).strip() if len(row) > 2 and pd.notna(row[2]) else ""
        m_conta = re.match(r"^(\d{2}\.\d{2}\.\d{2})\s+(.*)$", c2)
        if m_conta and cur_perfil:
            rows.append({
                "data_ref": cur_data,
                "perfil_erp": cur_perfil,
                "cod_conta": m_conta.group(1),
                "conta": m_conta.group(2).strip(),
                "saldo_anterior": _to_float_br(row[9]) if len(row) > 9 else 0.0,
                "movimento": _to_float_br(row[12]) if len(row) > 12 else 0.0,
                "saldo_atual": _to_float_br(row[14]) if len(row) > 14 else 0.0,
            })

    return _montar_saida_erp(rows, cur_data)


def parse_erp_posicao(uploaded_file) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Detecta automaticamente se o arquivo do ERP é .pdf ou .xlsx."""
    nome = getattr(uploaded_file, "name", str(uploaded_file)).lower()
    if nome.endswith(".pdf"):
        return _parse_erp_pdf(uploaded_file)
    return _parse_erp_xlsx(uploaded_file)