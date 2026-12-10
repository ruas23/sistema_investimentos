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

# De-Para oficial entre Código XML, Nome XML e Perfil ERP (Trust)
CADASTRO_PLANOS = [
    ("018657", "UNIVALIPREVIDENCIA", "UNIVALI CONSERVADOR"),
    ("023785", "UNIVALIPREVIDENCIA MODERADO", "UNIVALI MODERADO"),
    ("023786", "UNIVALIPREVIDENCIA ARROJADO", "UNIVALI ARROJADO"),
    ("020542", "UNIVALIPREVIDENCIA - BD", "UNIVALI SUBMASSA BD"),
    ("018658", "INDUSTRIAPREV MODERADO", "PREVITÊ MODERADO"),
    ("018659", "INDUSTRIAPREV CONSERVADOR", "PREVITÊ CONSERVADOR"),
    ("018660", "INDUSTRIAPREV ARROJADO", "PREVITÊ ARROJADO"),
    ("018661", "LUNELLIPREV", "LUNELLIPREV"),
    ("018662", "PREVFIEPA", "PREVFIEPA"),
    ("018663", "PREVISC SISTEMA FIEP ATIVO", "PREVISC - SISTEMA FIEP ATIVO"),
    ("018664", "PREVFIEA", "PREVFIEA"),
    ("018665", "PREVISC SISTEMA FIEP ASSISTIDO BD", "PREVISC - SISTEMA FIEP ASSISTIDO BD"),
    ("018666", "PREVISC SISTEMA FIEP ASSISTIDO CD", "PREVISC - SISTEMA FIEP ASSISTIDO CD"),
    ("018667", "PREVISC-FIESC", "PREVISC - FIESC"),
    ("018668", "PREVISC-FECOMERCIO SESC SC", "PREVISC - FECOMERCIO/SESC"),
    ("018669", "PREVISC-SENAI-PI", "PREVISC - SENAI - PI"),
    ("018671", "PREVISC SENAI-MA", "PREVISC - SENAI - MA"),
    ("018672", "FIESCPREV", "FIESCPREV CONSERVADOR"),
    ("018673", "SESCPREV-SC", "SESCPREV"),
    ("018674", "SESI-PIPREV", "SESI - PIPREV"),
    ("018675", "FIEMTPREV", "FIEMTPREV"),
    ("018676", "SENAI-PIPREV", "SENAI - PIPREV"),
    ("018677", "UNERJ PREV", "UNERJPREV"),
    ("018678", "SENACPREV", "SENACPREV"),
    ("018679", "PREVSENAI-MA", "PREVSENAI - MA"),
    ("018686", "PREVISC-PGA", "PGA"),
    ("020527", "FIESCPREV - SEMIMODERADO", "FIESCPREV SEMIMODERADO"),
    ("020526", "FIESCPREV - MODERADO", "FIESCPREV MODERADO"),
    ("020528", "FIESCPREV SUBMASSA BD", "FIESCPREV SUBMASSA BD"),
    ("020525", "FIESCPREV - ARROJADO", "FIESCPREV ARROJADO"),
]


def get_df_cadastro() -> pd.DataFrame:
    return pd.DataFrame(
        CADASTRO_FUNDOS,
        columns=["isin", "Nome do Ativo", "Gestora", "Segmento", "Estratégia"],
    )


def get_df_planos() -> pd.DataFrame:
    return pd.DataFrame(
        CADASTRO_PLANOS,
        columns=["codcart", "plano_xml", "perfil_erp"],
    )


def classificar_posicoes(df_pos: pd.DataFrame, df_db_extra: pd.DataFrame = None) -> pd.DataFrame:
    """Cruza as posições com o cadastro de fundos e aplica a regra de NTN-B."""
    df_cad = get_df_cadastro()

    if df_db_extra is not None and not df_db_extra.empty:
        cols = ["isin", "Nome do Ativo", "Gestora", "Segmento", "Estratégia"]
        df_extra = df_db_extra[[c for c in cols if c in df_db_extra.columns]].drop_duplicates(subset=["isin"])
        df_cad = pd.concat([df_cad, df_extra], ignore_index=True).drop_duplicates(subset=["isin"], keep="first")

    df = df_pos.merge(df_cad, on="isin", how="left")

    # Regra automática para Títulos Públicos (NTN-B -> RF ALM / Previsc)
    mask_tp = df["tipo_xml"] == "Título Público"
    if mask_tp.any():
        ano_venc = df.loc[mask_tp, "dtvencimento"].astype(str).str[:4]
        cupom_str = df.loc[mask_tp, "cupom"].map(lambda x: f"{x:g}".replace(".", ","))
        df.loc[mask_tp, "Nome do Ativo"] = "NTN-B " + ano_venc + " " + cupom_str
        df.loc[mask_tp, "Gestora"] = "Previsc"
        df.loc[mask_tp, "Segmento"] = "Renda Fixa"
        df.loc[mask_tp, "Estratégia"] = "RF ALM"

    return df