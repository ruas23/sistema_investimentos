import numpy as np
import pandas as pd

# Política de Investimentos 2027-2031 (extraída de CONSOLIDADO DADOS PI.xlsx - Planilha3)
# Estrutura de segs: (minimo, objetivo_2027, maximo, limite_legal_4994)
POLITICAS_2027 = {
    'PREVISC-PGA': {'meta_desc': '90% CDI a.a.', 'meta': 0.1103, 'ret_esp': 0.1103, 'vol_esp': 0.0048, 'segs': {'Renda Fixa': (0.2, 1.0, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC-FIESC': {'meta_desc': 'INPC + 4,80% a.a.', 'meta': 0.1025, 'ret_esp': 0.1025, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 1.0, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC-FECOMERCIO SESC SC': {'meta_desc': '90% CDI a.a.', 'meta': 0.1103, 'ret_esp': 0.1103, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 1.0, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC SENAI-MA': {'meta_desc': 'INPC + 4,75% a.a.', 'meta': 0.1020, 'ret_esp': 0.1103, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9404, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0127, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0047, 0.15, 0.15), 'Exterior': (0.0, 0.0422, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC-SENAI-PI': {'meta_desc': 'INPC + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1103, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9795, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0035, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0041, 0.15, 0.15), 'Exterior': (0.0, 0.0129, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC SISTEMA FIEP ASSISTIDO BD': {'meta_desc': 'INPC + 4,36% a.a.', 'meta': 0.0979, 'ret_esp': 0.1103, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9901, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0080, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0018, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNERJ PREV': {'meta_desc': 'INPC + 4,50% a.a.', 'meta': 0.0993, 'ret_esp': 0.1103, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9901, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0080, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0018, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'SENACPREV': {'meta_desc': 'INPC + 4,91% a.a.', 'meta': 0.1037, 'ret_esp': 0.1103, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9901, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0080, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0018, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'SESCPREV-SC': {'meta_desc': 'INPC + 4,27% a.a.', 'meta': 0.0969, 'ret_esp': 0.1011, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9270, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0305, 0.15, 0.15), 'Exterior': (0.0, 0.0425, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'SENAI-PIPREV': {'meta_desc': 'INPC + 4,25% a.a.', 'meta': 0.0967, 'ret_esp': 0.1004, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.8790, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0804, 0.15, 0.15), 'Exterior': (0.0, 0.0406, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'SESI-PIPREV': {'meta_desc': 'INPC + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1001, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.8711, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0973, 0.15, 0.15), 'Exterior': (0.0, 0.0316, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIEMTPREV': {'meta_desc': 'INPC + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1001, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.8713, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0973, 0.15, 0.15), 'Exterior': (0.0, 0.0314, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVSENAI-MA': {'meta_desc': 'INPC + 4,92% a.a.', 'meta': 0.1038, 'ret_esp': 0.1011, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.8852, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0718, 0.15, 0.15), 'Exterior': (0.0, 0.0429, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'LUNELLIPREV': {'meta_desc': 'IPCA + 5,25% a.a.', 'meta': 0.1072, 'ret_esp': 0.1148, 'vol_esp': 0.0149, 'segs': {'Renda Fixa': (0.2, 0.7217, 1.0, 1.0), 'Renda Variável': (0.0, 0.0500, 0.7, 0.7), 'Estruturados': (0.0, 0.0543, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0940, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVFIEPA': {'meta_desc': 'INPC + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1013, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9717, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0283, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVFIEA': {'meta_desc': 'INPC + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1013, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9717, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0283, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC SISTEMA FIEP ATIVO': {'meta_desc': 'INPC + 4,36% a.a.', 'meta': 0.0979, 'ret_esp': 0.1066, 'vol_esp': 0.0130, 'segs': {'Renda Fixa': (0.2, 0.7996, 1.0, 1.0), 'Renda Variável': (0.0, 0.0309, 0.7, 0.7), 'Estruturados': (0.0, 0.0500, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0504, 0.15, 0.15), 'Exterior': (0.0, 0.0691, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC SISTEMA FIEP ASSISTIDO CD': {'meta_desc': 'INPC + 4,36% a.a.', 'meta': 0.0979, 'ret_esp': 0.1013, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9675, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0022, 0.15, 0.15), 'Exterior': (0.0, 0.0302, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'INDUSTRIAPREV CONSERVADOR': {'meta_desc': 'CDI a.a.', 'meta': 0.1225, 'ret_esp': 0.1225, 'vol_esp': 0.0100, 'segs': {'Renda Fixa': (0.2, 0.9461, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0539, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'INDUSTRIAPREV MODERADO': {'meta_desc': 'CDI + 1,00% a.a.', 'meta': 0.1337, 'ret_esp': 0.1337, 'vol_esp': 0.0450, 'segs': {'Renda Fixa': (0.2, 0.6500, 1.0, 1.0), 'Renda Variável': (0.0, 0.1500, 0.7, 0.7), 'Estruturados': (0.0, 0.1200, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'INDUSTRIAPREV ARROJADO': {'meta_desc': 'CDI + 2,00% a.a.', 'meta': 0.1450, 'ret_esp': 0.1450, 'vol_esp': 0.0750, 'segs': {'Renda Fixa': (0.2, 0.5452, 1.0, 1.0), 'Renda Variável': (0.0, 0.2832, 0.7, 0.7), 'Estruturados': (0.0, 0.1096, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0620, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV SUBMASSA BD': {'meta_desc': 'INPC + 4,93% a.a.', 'meta': 0.1039, 'ret_esp': 0.1013, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9987, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0013, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV': {'meta_desc': '70% CDI + 30% (IPCA+4,93%) a.a.', 'meta': 0.1190, 'ret_esp': 0.1190, 'vol_esp': 0.0069, 'segs': {'Renda Fixa': (0.2, 0.9192, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0079, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0228, 0.15, 0.15), 'Exterior': (0.0, 0.0500, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV - SEMIMODERADO': {'meta_desc': 'CDI + 0,50% a.a.', 'meta': 0.1281, 'ret_esp': 0.1281, 'vol_esp': 0.0250, 'segs': {'Renda Fixa': (0.2, 0.7500, 1.0, 1.0), 'Renda Variável': (0.0, 0.0706, 0.7, 0.7), 'Estruturados': (0.0, 0.0800, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0195, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV - MODERADO': {'meta_desc': 'CDI + 1,00% a.a.', 'meta': 0.1337, 'ret_esp': 0.1337, 'vol_esp': 0.0375, 'segs': {'Renda Fixa': (0.2, 0.6597, 1.0, 1.0), 'Renda Variável': (0.0, 0.1197, 0.7, 0.7), 'Estruturados': (0.0, 0.1200, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0206, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV - ARROJADO': {'meta_desc': 'CDI + 2,00% a.a.', 'meta': 0.1450, 'ret_esp': 0.1450, 'vol_esp': 0.0750, 'segs': {'Renda Fixa': (0.2, 0.5335, 1.0, 1.0), 'Renda Variável': (0.0, 0.2853, 0.7, 0.7), 'Estruturados': (0.0, 0.1007, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0255, 0.15, 0.15), 'Exterior': (0.0, 0.0550, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNIVALIPREVIDENCIA - BD': {'meta_desc': 'INPC + 4,89% a.a.', 'meta': 0.1034, 'ret_esp': 0.1013, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9943, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0049, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0008, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNIVALIPREVIDENCIA': {'meta_desc': '70% CDI + 30% (IPCA+4,89%) a.a.', 'meta': 0.1189, 'ret_esp': 0.1189, 'vol_esp': 0.0064, 'segs': {'Renda Fixa': (0.2, 0.9283, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0048, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0168, 0.15, 0.15), 'Exterior': (0.0, 0.0500, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNIVALIPREVIDENCIA MODERADO': {'meta_desc': 'CDI + 0,50% a.a.', 'meta': 0.1281, 'ret_esp': 0.1281, 'vol_esp': 0.0250, 'segs': {'Renda Fixa': (0.2, 0.7455, 1.0, 1.0), 'Renda Variável': (0.0, 0.0708, 0.7, 0.7), 'Estruturados': (0.0, 0.0800, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0237, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNIVALIPREVIDENCIA ARROJADO': {'meta_desc': 'CDI + 1,00% a.a.', 'meta': 0.1337, 'ret_esp': 0.1337, 'vol_esp': 0.0415, 'segs': {'Renda Fixa': (0.2, 0.6505, 1.0, 1.0), 'Renda Variável': (0.0, 0.1366, 0.7, 0.7), 'Estruturados': (0.0, 0.1200, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0129, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
}

SEGMENTOS_ORDEM = [
    "Renda Fixa",
    "Renda Variável",
    "Estruturados",
    "Exterior",
    "Op. Participantes",
    "Imobiliário",
]

# Parâmetros Aditus 2027 (aba Vol): Estratégia -> (vol_anual_decimal, retorno_2027_decimal, grupo_correlacao)
ESTRATEGIAS_RISCO = {
    "RF - Caixa": (0.0025, 0.1225, "RF - Caixa"),
    "RF - Ativa IPCA": (0.0150, 0.1225, "RF - RF Ativa"),
    "RF - Caixa Crédito Privado": (0.0048, 0.1253, "RF - Caixa Crédito Privado"),
    "RF - Crédito Privado HG IPCA": (0.0286, 0.1090, "RF - Crédito Privado HG IPCA"),
    "RF - Crédito Privado Tradicional": (0.0191, 0.1281, "RF - Crédito Privado Tradicional"),
    "RF - Crédito Privado HG": (0.0286, 0.1393, "RF - Crédito Privado Tradicional"),
    "RF - RF Ativa": (0.0150, 0.1281, "RF - RF Ativa"),
    "RF ALM": (0.0136, 0.0520, "RF ALM"),
    "RV - Ibovespa Ativo": (0.2400, 0.2087, "RV - Ibovespa Ativo"),
    "RV - Ibovespa Passivo": (0.2200, 0.1850, "RV - Ibovespa Passivo"),
    "EST - MM Estruturados": (0.0520, 0.1393, "EST - MM Estruturados"),
    "EST - FIP Estruturados": (0.0126, 0.1151, "EST - FIP Estruturados"),
    "EXT - Renda Fixa (com hedge)": (0.0250, 0.1360, "EXT - Renda Fixa (com hedge)"),
    "EXT - Renda Variável (sem hedge)": (0.2000, 0.0374, "EXT - Renda Variável (sem hedge)"),
    "Empréstimos": (0.0136, 0.1331, "Empréstimos"),
}

# Matriz de Correlação Aditus (triangular inferior, em %)
_CORR_ORDEM = [
    "RF - Caixa",
    "RF - Caixa Crédito Privado",
    "RF - Crédito Privado Tradicional",
    "RF - Crédito Privado HG IPCA",
    "RF - RF Ativa",
    "RF ALM",
    "EST - MM Estruturados",
    "EST - FIP Estruturados",
    "RV - Ibovespa Passivo",
    "RV - Ibovespa Ativo",
    "EXT - Renda Variável (sem hedge)",
    "EXT - Renda Fixa (com hedge)",
    "Empréstimos",
]

_CORR_LOWER = [
    [100.0],
    [51.52, 100.0],
    [51.52, 100.0, 100.0],
    [51.52, 100.0, 100.0, 100.0],
    [100.0, 51.52, 51.52, 51.52, 100.0],
    [-6.48, -3.50, -3.50, -3.50, -6.48, 100.0],
    [19.23, 41.57, 41.57, 41.57, 19.23, -1.66, 100.0],
    [-6.48, -3.50, -3.50, -3.50, -6.48, 100.0, -1.66, 100.0],
    [0.08, 31.98, 31.98, 31.98, 0.08, -13.12, 49.78, -13.12, 100.0],
    [0.08, 31.98, 31.98, 31.98, 0.08, -13.12, 49.78, -13.12, 100.0, 100.0],
    [-16.26, -5.29, -5.29, -5.29, -16.26, -8.68, 4.63, -8.68, -14.75, -14.75, 100.0],
    [-3.14, 7.49, 7.49, 7.49, -3.14, -10.06, 23.07, -10.06, 36.06, 36.06, 4.64, 100.0],
    [-8.95, -5.25, -5.25, -5.25, -8.95, 96.97, -2.06, 96.97, -16.72, -16.72, -7.23, -9.97, 100.0],
]


def _get_corr_matrix() -> pd.DataFrame:
    n = len(_CORR_ORDEM)
    mat = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1):
            val = _CORR_LOWER[i][j] / 100.0
            mat[i, j] = val
            mat[j, i] = val
    return pd.DataFrame(mat, index=_CORR_ORDEM, columns=_CORR_ORDEM)


def obter_politica_plano(df_plano: pd.DataFrame) -> dict:
    """
    Retorna a política do plano selecionado (se houver apenas 1)
    ou calcula a política consolidada ponderada pelo PL dos planos filtrados.
    """
    planos_presentes = df_plano["plano_xml"].dropna().unique().tolist()

    if len(planos_presentes) == 1 and planos_presentes[0] in POLITICAS_2027:
        return POLITICAS_2027[planos_presentes[0]]

    pl_por_plano = df_plano.groupby("plano_xml")["financeiro"].sum()
    pl_total = pl_por_plano.sum()
    if pl_total <= 0:
        return POLITICAS_2027["PREVISC-PGA"]

    segs_cons = {s: [0.0, 0.0, 0.0, 0.0] for s in SEGMENTOS_ORDEM}
    meta_cons, ret_cons, vol_cons = 0.0, 0.0, 0.0

    for plano, pl in pl_por_plano.items():
        pol = POLITICAS_2027.get(plano)
        if not pol:
            continue
        w = pl / pl_total
        meta_cons += w * pol["meta"]
        ret_cons += w * pol["ret_esp"]
        vol_cons += w * pol["vol_esp"]
        for s in SEGMENTOS_ORDEM:
            mn, obj, mx, leg = pol["segs"][s]
            segs_cons[s][0] += w * mn
            segs_cons[s][1] += w * obj
            segs_cons[s][2] += w * mx
            segs_cons[s][3] = leg

    return {
        "meta_desc": f"Ponderado pelo PL ({len(planos_presentes)} planos)",
        "meta": meta_cons,
        "ret_esp": ret_cons,
        "vol_esp": vol_cons,
        "segs": {s: tuple(v) for s, v in segs_cons.items()},
    }


def calcular_risco_carteira(df_plano: pd.DataFrame) -> tuple[float, float, pd.DataFrame]:
    """Calcula a volatilidade matricial (Aditus) e o retorno esperado 2027 da carteira atual."""
    total = df_plano["financeiro"].sum()
    if total <= 0:
        return 0.0, 0.0, pd.DataFrame()

    df_est = df_plano.groupby("Estratégia", as_index=False)["financeiro"].sum()
    df_est["Peso"] = df_est["financeiro"] / total

    df_est["Vol. Individual"] = df_est["Estratégia"].map(lambda e: ESTRATEGIAS_RISCO.get(e, (0.0, 0.0, None))[0])
    df_est["Retorno 2027"] = df_est["Estratégia"].map(lambda e: ESTRATEGIAS_RISCO.get(e, (0.0, 0.0, None))[1])
    df_est["Grupo Corr"] = df_est["Estratégia"].map(lambda e: ESTRATEGIAS_RISCO.get(e, (0.0, 0.0, None))[2])

    ret_carteira = (df_est["Peso"] * df_est["Retorno 2027"]).sum()

    # Vetor de (peso * vol) alinhado à matriz de correlação
    corr_df = _get_corr_matrix()
    w_vol = pd.Series(0.0, index=_CORR_ORDEM)
    for _, r in df_est.iterrows():
        grp = r["Grupo Corr"]
        if grp in w_vol.index:
            w_vol[grp] += r["Peso"] * r["Vol. Individual"]

    v = w_vol.values
    var_port = float(v @ corr_df.values @ v.T)
    vol_port = float(np.sqrt(max(var_port, 0.0)))

    df_det = df_est[["Estratégia", "financeiro", "Peso", "Vol. Individual", "Retorno 2027"]].sort_values("financeiro", ascending=False)
    return vol_port, ret_carteira, df_det