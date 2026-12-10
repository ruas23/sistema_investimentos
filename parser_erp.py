import re
import pandas as pd
from cadastro_ativos import get_df_planos


def _to_float(val) -> float:
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0


def parse_erp_posicao(uploaded_file) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """
    Lê o relatório 'Posição da Cota - Analítico' do ERP (Trust).
    Retorna:
    - df_erp_contas: tabela completa com todas as contas de todos os perfis
    - df_emprestimos: linhas da conta 08.00.00 prontas para unir com as posições dos XMLs
    - data_ref_str: data de referência encontrada no relatório (DD/MM/YYYY)
    """
    df_raw = pd.read_excel(uploaded_file, sheet_name=0, header=None)

    rows = []
    cur_perfil = None
    cur_data = ""

    for _, row in df_raw.iterrows():
        c0 = str(row[0]).strip() if pd.notna(row[0]) else ""

        if c0 == "Perfil":
            # Procura o valor do perfil nas colunas seguintes (normalmente col 4)
            vals = [str(row[c]).strip() for c in range(1, min(10, len(row))) if pd.notna(row[c])]
            cur_perfil = vals[0] if vals else None
            continue

        if c0.startswith("Referência"):
            m = re.search(r"(\d{2}/\d{2}/\d{4})", c0)
            if m:
                cur_data = m.group(1)
            continue

        # Linhas de conta contábil (ex: "08.00.00    OPERAÇÕES COM PARTICIPANTES")
        c2 = str(row[2]).strip() if len(row) > 2 and pd.notna(row[2]) else ""
        m_conta = re.match(r"^(\d{2}\.\d{2}\.\d{2})\s+(.*)$", c2)
        if m_conta and cur_perfil:
            rows.append({
                "data_ref": cur_data,
                "perfil_erp": cur_perfil,
                "cod_conta": m_conta.group(1),
                "conta": m_conta.group(2).strip(),
                "saldo_anterior": _to_float(row[9]) if len(row) > 9 else 0.0,
                "movimento": _to_float(row[12]) if len(row) > 12 else 0.0,
                "saldo_atual": _to_float(row[14]) if len(row) > 14 else 0.0,
            })

    df_erp_contas = pd.DataFrame(rows)
    if df_erp_contas.empty:
        return df_erp_contas, pd.DataFrame(), cur_data

    # Cruza com o De-Para de Planos para obter codcart e plano_xml
    df_planos = get_df_planos()
    df_erp_contas = df_erp_contas.merge(df_planos, on="perfil_erp", how="left")

    # Extrai Empréstimos (conta 08.00.00) apenas dos planos individuais (exclui CONSOLIDADO)
    df_emp = df_erp_contas[
        (df_erp_contas["perfil_erp"] != "CONSOLIDADO")
        & (df_erp_contas["cod_conta"] == "08.00.00")
        & (df_erp_contas["saldo_atual"] != 0)
    ].copy()

    # Monta no mesmo schema das posições dos XMLs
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