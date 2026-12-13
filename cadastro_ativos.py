import pandas as pd

# Cadastro mestre de Fundos e Operações (ISIN -> Nome, Gestora, Segmento, Estratégia)
CADASTRO_FUNDOS = [
    ("BR0F3FCTF007", "Porto Belo DI", "Icatu Vanguarda", "Renda Fixa", "RF - Caixa"),
    ("BRVIRFCTF000", "Tivio Institucional", "TIVIO", "Renda Fixa", "RF - Caixa Crédito Privado"),
    ("BR0IRSCTF004", "Galés RF", "BRZ", "Renda Fixa", "RF - Crédito Privado HG"),
    ("BR0GWKCTF005", "Lobos RF Ativa", "Sulamerica", "Renda Fixa", "RF - RF Ativa"),
    ("BR04AECTF004", "Laranjeiras FIRF CP", "Icatu", "Renda Fixa", "RF - Crédito Privado Tradicional"),
    ("BRDSRRCTF002", "Desterro FIRF CP", "BRZ", "Renda Fixa", "RF - Crédito Privado HG"),
    ("BRCRD8CTF001", "Cardos RF Ativa", "Sulamerica", "Renda Fixa", "RF - Ativa IPCA"),
    ("BRPMC9CTF000", "PIMCO Global Credits", "PIMCO", "Exterior", "EXT - Renda Fixa (com hedge)"),
    ("BRPREVEMP000", "Op. Participantes", "PREVISC", "Op. Participantes", "Empréstimos"),
    ("BR0M53CTF001", "Itacorubi FIC FIM", "CSHG", "Estruturados", "EST - MM Estruturados"),
    ("BR09GXCTF000", "XP Flechas FIA", "Xp Asset", "Renda Variável", "RV - Ibovespa Ativo"),
    ("BR03Z0CTF004", "FIP Lacan III", "Lacan", "Estruturados", "EST - FIP Estruturados"),
    ("BR0ECVCTF009", "BOVV11", "Itau", "Renda Variável", "RV - Ibovespa Passivo"),
]

# De-Para oficial: (codcart, plano_xml, perfil_erp, Modalidade, CNPB, CNPJ)
CADASTRO_PLANOS = [
    ("018657", "UNIVALIPREVIDENCIA", "UNIVALI CONSERVADOR", "CV", "1998.0055-18", "48.307.012/0001-90"),
    ("023785", "UNIVALIPREVIDENCIA MODERADO", "UNIVALI MODERADO", "CV", "1998.0055-18", "48.307.012/0001-90"),
    ("023786", "UNIVALIPREVIDENCIA ARROJADO", "UNIVALI ARROJADO", "CV", "1998.0055-18", "48.307.012/0001-90"),
    ("020542", "UNIVALIPREVIDENCIA - BD", "UNIVALI SUBMASSA BD", "CV", "1998.0055-18", "48.307.012/0001-90"),
    ("018658", "INDUSTRIAPREV MODERADO", "PREVITÊ MODERADO", "CD", "2015.0006-74", "48.307.600/0001-23"),
    ("018659", "INDUSTRIAPREV CONSERVADOR", "PREVITÊ CONSERVADOR", "CD", "2015.0006-74", "48.307.600/0001-23"),
    ("018660", "INDUSTRIAPREV ARROJADO", "PREVITÊ ARROJADO", "CD", "2015.0006-74", "48.307.600/0001-23"),
    ("018661", "LUNELLIPREV", "LUNELLIPREV", "CD", "2018.0017-11", "48.307.673/0001-15"),
    ("018662", "PREVFIEPA", "PREVFIEPA", "CD", "2008.0031-83", "48.307.408/0001-37"),
    ("018663", "PREVISC SISTEMA FIEP ATIVO", "PREVISC - SISTEMA FIEP ATIVO", "CV", "1997.0032-11", "48.306.964/0001-99"),
    ("018664", "PREVFIEA", "PREVFIEA", "CD", "2009.0033-65", "48.307.454/0001-36"),
    ("018665", "PREVISC SISTEMA FIEP ASSISTIDO BD", "PREVISC - SISTEMA FIEP ASSISTIDO BD", "CV", "1997.0032-11", "48.306.964/0001-99"),
    ("018666", "PREVISC SISTEMA FIEP ASSISTIDO CD", "PREVISC - SISTEMA FIEP ASSISTIDO CD", "CV", "1997.0032-11", "48.306.964/0001-99"),
    ("018667", "PREVISC-FIESC", "PREVISC - FIESC", "BD", "1987.0002-18", "48.306.713/0001-04"),
    ("018668", "PREVISC-FECOMERCIO SESC SC", "PREVISC - FECOMERCIO/SESC", "BD", "1993.0013-11", "48.306.826/0001-00"),
    ("018669", "PREVISC-SENAI-PI", "PREVISC - SENAI - PI", "BD", "1992.0016-18", "48.306.812/0001-96"),
    ("018671", "PREVISC SENAI-MA", "PREVISC - SENAI - MA", "BD", "1994.0019-92", "48.306.860/0001-84"),
    ("018672", "FIESCPREV", "FIESCPREV CONSERVADOR", "CV", "2000.0061-83", "48.307.116/0001-02"),
    ("018673", "SESCPREV-SC", "SESCPREV", "CD", "2006.0014-11", "48.307.299/0001-58"),
    ("018674", "SESI-PIPREV", "SESI - PIPREV", "CD", "2013.0012-74", "48.307.564/0001-06"),
    ("018675", "FIEMTPREV", "FIEMTPREV", "CD", "2007.0012-92", "48.307.358/0001-98"),
    ("018676", "SENAI-PIPREV", "SENAI - PIPREV", "CD", "2005.0048-47", "48.307.265/0001-63"),
    ("018677", "UNERJ PREV", "UNERJPREV", "CV", "1998.0041-47", "48.306.999/0001-28"),
    ("018678", "SENACPREV", "SENACPREV", "CV", "1999.0021-56", "48.307.046/0001-84"),
    ("018679", "PREVSENAI-MA", "PREVSENAI - MA", "CD", "2006.0058-47", "48.307.339/0001-61"),
    ("018686", "PREVISC-PGA", "PGA", "PGA", "-", "-"),
    ("020527", "FIESCPREV - SEMIMODERADO", "FIESCPREV SEMIMODERADO", "CV", "2000.0061-83", "48.307.116/0001-02"),
    ("020526", "FIESCPREV - MODERADO", "FIESCPREV MODERADO", "CV", "2000.0061-83", "48.307.116/0001-02"),
    ("020528", "FIESCPREV SUBMASSA BD", "FIESCPREV SUBMASSA BD", "CV", "2000.0061-83", "48.307.116/0001-02"),
    ("020525", "FIESCPREV - ARROJADO", "FIESCPREV ARROJADO", "CV", "2000.0061-83", "48.307.116/0001-02"),
]

MODALIDADES_ORDEM = ["CD", "CV", "BD", "PGA"]


def get_df_cadastro() -> pd.DataFrame:
    return pd.DataFrame(
        CADASTRO_FUNDOS,
        columns=["isin", "Nome do Ativo", "Gestora", "Segmento", "Estratégia"],
    )


def get_df_planos() -> pd.DataFrame:
    return pd.DataFrame(
        CADASTRO_PLANOS,
        columns=["codcart", "plano_xml", "perfil_erp", "Modalidade", "CNPB", "CNPJ"],
    )


def classificar_posicoes(df_pos: pd.DataFrame, df_db_extra: pd.DataFrame = None) -> pd.DataFrame:
    """Cruza posições com cadastro de fundos, modalidade dos planos e aplica regra de NTN-B."""
    df_cad = get_df_cadastro()

    if df_db_extra is not None and not df_db_extra.empty:
        cols = ["isin", "Nome do Ativo", "Gestora", "Segmento", "Estratégia"]
        df_extra = df_db_extra[[c for c in cols if c in df_db_extra.columns]].drop_duplicates(subset=["isin"])
        df_cad = pd.concat([df_cad, df_extra], ignore_index=True).drop_duplicates(subset=["isin"], keep="first")

    df = df_pos.merge(df_cad, on="isin", how="left")

    # Cruza Modalidade, CNPB e CNPJ do plano via codcart
    df_planos_info = get_df_planos()[["codcart", "Modalidade", "CNPB", "CNPJ"]].drop_duplicates(subset=["codcart"])
    df["codcart"] = df["codcart"].astype(str).str.zfill(6)
    df = df.merge(df_planos_info, on="codcart", how="left")
    df["Modalidade"] = df["Modalidade"].fillna("Outros")

    # Regra automática para Títulos Públicos (NTN-B -> RF ALM / Previsc)
    mask_tp = df["tipo_xml"] == "Título Público"
    if mask_tp.any():
        ano_venc = df.loc[mask_tp, "dtvencimento"].astype(str).str[:4]
        cupom_str = df.loc[mask_tp, "cupom"].map(lambda x: f"{x:g}".replace(".", ","))
        df.loc[mask_tp, "Nome do Ativo"] = "NTN-B " + ano_venc + " " + cupom_str
        df.loc[mask_tp, "Gestora"] = "PREVISC"
        df.loc[mask_tp, "Segmento"] = "Renda Fixa"
        df.loc[mask_tp, "Estratégia"] = "RF ALM"

    # Coluna limpa para o filtro de Ativos (agrupa NTN-Bs sob um único nome)
    df["Ativo_Filtro"] = df["Nome do Ativo"].fillna(df["isin"])
    df.loc[mask_tp, "Ativo_Filtro"] = "RF - ALM (NTN-B)"

    return df