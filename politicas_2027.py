import numpy as np
import pandas as pd

# Política de Investimentos 2027-2031 por Segmento (30 planos/perfis)
# Estrutura de segs: (minimo, objetivo_2027, maximo, limite_legal_4994)
POLITICAS_2027 = {
    'PREVISC-PGA': {'meta_desc': '90% CDI a.a.', 'meta': 0.1103, 'ret_esp': 0.1007, 'vol_esp': 0.0048, 'segs': {'Renda Fixa': (0.2, 1.0, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC-FIESC': {'meta_desc': 'INPC + 4,80% a.a.', 'meta': 0.1025, 'ret_esp': 0.1007, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 1.0, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC-FECOMERCIO SESC SC': {'meta_desc': '90% CDI a.a.', 'meta': 0.1103, 'ret_esp': 0.1007, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 1.0, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC SENAI-MA': {'meta_desc': 'INPC + 4,75% a.a.', 'meta': 0.1020, 'ret_esp': 0.1085, 'vol_esp': 0.0090, 'segs': {'Renda Fixa': (0.2, 0.9404, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0127, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0047, 0.15, 0.15), 'Exterior': (0.0, 0.0422, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC-SENAI-PI': {'meta_desc': 'INPC + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1082, 'vol_esp': 0.0096, 'segs': {'Renda Fixa': (0.2, 0.9795, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0035, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0041, 0.15, 0.15), 'Exterior': (0.0, 0.0129, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC SISTEMA FIEP ASSISTIDO BD': {'meta_desc': 'INPC + 4,36% a.a.', 'meta': 0.0979, 'ret_esp': 0.1090, 'vol_esp': 0.0108, 'segs': {'Renda Fixa': (0.2, 0.9902, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0080, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0018, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNERJ PREV': {'meta_desc': 'INPC + 4,50% a.a.', 'meta': 0.0993, 'ret_esp': 0.1045, 'vol_esp': 0.0054, 'segs': {'Renda Fixa': (0.2, 0.9664, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0020, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0014, 0.15, 0.15), 'Exterior': (0.0, 0.0302, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'SENACPREV': {'meta_desc': 'INPC + 4,91% a.a.', 'meta': 0.1037, 'ret_esp': 0.1031, 'vol_esp': 0.0044, 'segs': {'Renda Fixa': (0.2, 0.9318, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0014, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0337, 0.15, 0.15), 'Exterior': (0.0, 0.0331, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'SESCPREV-SC': {'meta_desc': 'INPC + 4,27% a.a.', 'meta': 0.0969, 'ret_esp': 0.1011, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9270, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0305, 0.15, 0.15), 'Exterior': (0.0, 0.0426, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'SENAI-PIPREV': {'meta_desc': 'INPC + 4,25% a.a.', 'meta': 0.0967, 'ret_esp': 0.1004, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.8790, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0804, 0.15, 0.15), 'Exterior': (0.0, 0.0406, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'SESI-PIPREV': {'meta_desc': 'INPC + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1001, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.8712, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0973, 0.15, 0.15), 'Exterior': (0.0, 0.0316, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIEMTPREV': {'meta_desc': 'IPCA + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1001, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.8713, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0973, 0.15, 0.15), 'Exterior': (0.0, 0.0314, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVSENAI-MA': {'meta_desc': 'INPC + 4,92% a.a.', 'meta': 0.1038, 'ret_esp': 0.1011, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.8852, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0718, 0.15, 0.15), 'Exterior': (0.0, 0.0429, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'LUNELLIPREV': {'meta_desc': 'IPCA + 5,25% a.a.', 'meta': 0.1072, 'ret_esp': 0.1148, 'vol_esp': 0.0149, 'segs': {'Renda Fixa': (0.2, 0.7217, 1.0, 1.0), 'Renda Variável': (0.0, 0.0500, 0.7, 0.7), 'Estruturados': (0.0, 0.0543, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0940, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVFIEPA': {'meta_desc': 'IPCA + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1013, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9717, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0283, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVFIEA': {'meta_desc': 'IPCA + 4,26% a.a.', 'meta': 0.0968, 'ret_esp': 0.1013, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9717, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0283, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC SISTEMA FIEP ATIVO': {'meta_desc': 'IPCA + 4,36% a.a.', 'meta': 0.0979, 'ret_esp': 0.1066, 'vol_esp': 0.0130, 'segs': {'Renda Fixa': (0.2, 0.7996, 1.0, 1.0), 'Renda Variável': (0.0, 0.0309, 0.7, 0.7), 'Estruturados': (0.0, 0.0500, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0504, 0.15, 0.15), 'Exterior': (0.0, 0.0691, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'PREVISC SISTEMA FIEP ASSISTIDO CD': {'meta_desc': 'IPCA + 4,36% a.a.', 'meta': 0.0979, 'ret_esp': 0.1013, 'vol_esp': 0.0025, 'segs': {'Renda Fixa': (0.2, 0.9675, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0022, 0.15, 0.15), 'Exterior': (0.0, 0.0302, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'INDUSTRIAPREV CONSERVADOR': {'meta_desc': 'CDI a.a.', 'meta': 0.1225, 'ret_esp': 0.1069, 'vol_esp': 0.0100, 'segs': {'Renda Fixa': (0.2, 0.9461, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0539, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'INDUSTRIAPREV MODERADO': {'meta_desc': 'CDI + 1,00% a.a.', 'meta': 0.1337, 'ret_esp': 0.1185, 'vol_esp': 0.0450, 'segs': {'Renda Fixa': (0.2, 0.6500, 1.0, 1.0), 'Renda Variável': (0.0, 0.1500, 0.7, 0.7), 'Estruturados': (0.0, 0.1200, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'INDUSTRIAPREV ARROJADO': {'meta_desc': 'CDI + 2,00% a.a.', 'meta': 0.1450, 'ret_esp': 0.1273, 'vol_esp': 0.0750, 'segs': {'Renda Fixa': (0.2, 0.5452, 1.0, 1.0), 'Renda Variável': (0.0, 0.2832, 0.7, 0.7), 'Estruturados': (0.0, 0.1096, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0, 0.15, 0.15), 'Exterior': (0.0, 0.0620, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV SUBMASSA BD': {'meta_desc': 'INPC + 4,93% a.a.', 'meta': 0.1039, 'ret_esp': 0.1090, 'vol_esp': 0.0113, 'segs': {'Renda Fixa': (0.2, 0.9987, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0013, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV': {'meta_desc': '70% CDI + 30% (IPCA+4,93%) a.a.', 'meta': 0.1190, 'ret_esp': 0.1063, 'vol_esp': 0.0069, 'segs': {'Renda Fixa': (0.2, 0.9192, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0079, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0228, 0.15, 0.15), 'Exterior': (0.0, 0.0500, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV - SEMIMODERADO': {'meta_desc': 'CDI + 0,50% a.a.', 'meta': 0.1281, 'ret_esp': 0.1119, 'vol_esp': 0.0250, 'segs': {'Renda Fixa': (0.2, 0.7500, 1.0, 1.0), 'Renda Variável': (0.0, 0.0706, 0.7, 0.7), 'Estruturados': (0.0, 0.0800, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0195, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV - MODERADO': {'meta_desc': 'CDI + 1,00% a.a.', 'meta': 0.1337, 'ret_esp': 0.1172, 'vol_esp': 0.0375, 'segs': {'Renda Fixa': (0.2, 0.6597, 1.0, 1.0), 'Renda Variável': (0.0, 0.1197, 0.7, 0.7), 'Estruturados': (0.0, 0.1200, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0206, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'FIESCPREV - ARROJADO': {'meta_desc': 'CDI + 2,00% a.a.', 'meta': 0.1450, 'ret_esp': 0.1275, 'vol_esp': 0.0750, 'segs': {'Renda Fixa': (0.2, 0.5335, 1.0, 1.0), 'Renda Variável': (0.0, 0.2853, 0.7, 0.7), 'Estruturados': (0.0, 0.1007, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0255, 0.15, 0.15), 'Exterior': (0.0, 0.0550, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNIVALIPREVIDENCIA - BD': {'meta_desc': 'INPC + 4,89% a.a.', 'meta': 0.1034, 'ret_esp': 0.1055, 'vol_esp': 0.0063, 'segs': {'Renda Fixa': (0.2, 0.9943, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0049, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0008, 0.15, 0.15), 'Exterior': (0.0, 0.0, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNIVALIPREVIDENCIA': {'meta_desc': '70% CDI + 30% (IPCA+4,89%) a.a.', 'meta': 0.1189, 'ret_esp': 0.1062, 'vol_esp': 0.0064, 'segs': {'Renda Fixa': (0.2, 0.9283, 1.0, 1.0), 'Renda Variável': (0.0, 0.0, 0.7, 0.7), 'Estruturados': (0.0, 0.0048, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0168, 0.15, 0.15), 'Exterior': (0.0, 0.0500, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNIVALIPREVIDENCIA MODERADO': {'meta_desc': 'CDI + 0,50% a.a.', 'meta': 0.1281, 'ret_esp': 0.1122, 'vol_esp': 0.0250, 'segs': {'Renda Fixa': (0.2, 0.7455, 1.0, 1.0), 'Renda Variável': (0.0, 0.0708, 0.7, 0.7), 'Estruturados': (0.0, 0.0800, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0237, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
    'UNIVALIPREVIDENCIA ARROJADO': {'meta_desc': 'CDI + 1,00% a.a.', 'meta': 0.1337, 'ret_esp': 0.1180, 'vol_esp': 0.0415, 'segs': {'Renda Fixa': (0.2, 0.6505, 1.0, 1.0), 'Renda Variável': (0.0, 0.1366, 0.7, 0.7), 'Estruturados': (0.0, 0.1200, 0.2, 0.2), 'Op. Participantes': (0.0, 0.0129, 0.15, 0.15), 'Exterior': (0.0, 0.0800, 0.1, 0.1), 'Imobiliário': (0.0, 0.0, 0.2, 0.2)}},
}

SEGMENTOS_ORDEM = [
    "Renda Fixa",
    "Renda Variável",
    "Estruturados",
    "Exterior",
    "Op. Participantes",
    "Imobiliário",
]

LIMITE_LEGAL_4994 = {
    "Renda Fixa": 1.00,
    "Renda Variável": 0.70,
    "Estruturados": 0.20,
    "Exterior": 0.10,
    "Op. Participantes": 0.15,
    "Imobiliário": 0.20,
}

# Catálogo de Ativos -> Mandato Aditus e Segmento
ATIVOS_MANDATOS_ORDEM = [
    ("Porto Belo DI", "Renda Fixa CDI - tradicional", "Renda Fixa"),
    ("Tivio Institucional", "Renda Fixa Caixa Crédito Privado", "Renda Fixa"),
    ("Laranjeiras FIRF CP", "Renda Fixa Crédito Privado Tradicional", "Renda Fixa"),
    ("Desterro FIRF CP", "Renda Fixa Crédito Privado", "Renda Fixa"),
    ("Galés RF", "Renda Fixa Crédito Privado", "Renda Fixa"),
    ("Cardos RF Ativa", "Renda Fixa Ativa", "Renda Fixa"),
    ("Lobos RF Ativa", "Renda Fixa Ativa", "Renda Fixa"),
    ("RF - ALM (NTN-B)", "Renda Fixa ALM", "Renda Fixa"),
    ("Itacorubi FIC FIM", "Multimercado Estruturado", "Estruturados"),
    ("FIP Lacan III", "Investimento Estruturado", "Estruturados"),
    ("BOVV11", "Renda Variável Passivo", "Renda Variável"),
    ("XP Flechas FIA", "Renda Variável Ativo", "Renda Variável"),
    ("Exterior RV (MSCI World)", "Investimento Exterior RV", "Exterior"),
    ("PIMCO Global Credits", "Investimento Exterior RF", "Exterior"),
    ("Op. Participantes", "Operações com Participantes", "Op. Participantes"),
    ("Dívida / Op. Contratadas", "Operações Contratadas", "Renda Fixa"),
]

# Limites Máximos Conjuntos (Slide 14 dos estudos de Fronteira Aditus)
_MANDATOS_CP = [
    "Renda Fixa Caixa Crédito Privado",
    "Renda Fixa Crédito Privado Tradicional",
    "Renda Fixa Crédito Privado",
]
_MANDATOS_RV = [
    "Renda Variável Passivo",
    "Renda Variável Ativo",
]

LIMITES_CONJUNTOS_2027 = {
    "PREVISC SISTEMA FIEP ATIVO": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.2500), ("Conjunto RV", _MANDATOS_RV, 0.0500)],
    "LUNELLIPREV": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.1000), ("Conjunto RV", _MANDATOS_RV, 0.1000)],
    "FIESCPREV": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.7000)],
    "FIESCPREV - SEMIMODERADO": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.4000), ("Conjunto RV", _MANDATOS_RV, 0.0800)],
    "FIESCPREV - MODERADO": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.4000), ("Conjunto RV", _MANDATOS_RV, 0.1500)],
    "FIESCPREV - ARROJADO": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.4000), ("Conjunto RV", _MANDATOS_RV, 0.3000)],
    "UNIVALIPREVIDENCIA": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.7000)],
    "UNIVALIPREVIDENCIA MODERADO": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.4000), ("Conjunto RV", _MANDATOS_RV, 0.0800)],
    "UNIVALIPREVIDENCIA ARROJADO": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.4000), ("Conjunto RV", _MANDATOS_RV, 0.3000)],
    "INDUSTRIAPREV CONSERVADOR": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.7000)],
    "INDUSTRIAPREV MODERADO": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.4000), ("Conjunto RV", _MANDATOS_RV, 0.1500)],
    "INDUSTRIAPREV ARROJADO": [("Conjunto Créd. Priv.", _MANDATOS_CP, 0.4000), ("Conjunto RV", _MANDATOS_RV, 0.3000)],
}

# Limites e Objetivos por Mandato Aditus (Todos os 30 planos/perfis)
# Formato: {plano_xml: {mandato_aditus: (minimo, objetivo_2027, maximo)}}
POLITICAS_MANDATOS_2027 = {
    # --- LOTE 1 (Planos 1 a 10 — com SENACPREV e UNERJ PREV consolidados CD + BD) ---
    "SENAI-PIPREV": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.7790, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 0.0250),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.0250),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0250),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0406, 0.0500),
        "Operações com Participantes": (0.0804, 0.0804, 0.0804),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "SENACPREV": {  # 94,88% Fronteira CD (Carteira 1) + 5,12% ALM BD (Carteira Otimizada)
        "Renda Fixa CDI - tradicional": (0.3795, 0.5555, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0706, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0010, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0055, 0.0293),
        "Renda Fixa Ativa": (0.0000, 0.0049, 0.0286),
        "Renda Fixa ALM": (0.2943, 0.2943, 0.2943),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0237),
        "Investimento Estruturado": (0.0014, 0.0014, 0.0014),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0331, 0.0484),
        "Operações com Participantes": (0.0337, 0.0337, 0.0337),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "UNERJ PREV": {  # 73,99% Fronteira CD (Carteira 1) + 26,01% ALM BD (Carteira Otimizada)
        "Renda Fixa CDI - tradicional": (0.2960, 0.4717, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0563, 0.0901),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0370),
        "Renda Fixa Crédito Privado": (0.0000, 0.0136, 0.0321),
        "Renda Fixa Ativa": (0.0000, 0.0198, 0.0383),
        "Renda Fixa ALM": (0.4050, 0.4050, 0.4050),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0185),
        "Investimento Estruturado": (0.0020, 0.0020, 0.0020),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0302, 0.0420),
        "Operações com Participantes": (0.0014, 0.0014, 0.0014),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "SESCPREV-SC": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.8270, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 0.0250),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.0250),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0250),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0426, 0.0500),
        "Operações com Participantes": (0.0305, 0.0305, 0.0305),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVSENAI-MA": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.7852, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 0.0250),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.0250),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0250),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0429, 0.0500),
        "Operações com Participantes": (0.0718, 0.0718, 0.0718),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "FIEMTPREV": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.7713, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 0.0250),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.0250),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0250),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0314, 0.0500),
        "Operações com Participantes": (0.0973, 0.0973, 0.0973),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVFIEPA": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.8717, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 0.0250),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.0250),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0250),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0283, 0.0500),
        "Operações com Participantes": (0.0000, 0.0000, 0.0000),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVFIEA": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.8717, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 0.0250),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.0250),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0250),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0283, 0.0500),
        "Operações com Participantes": (0.0000, 0.0000, 0.0000),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "SESI-PIPREV": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.7712, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 0.0250),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.0250),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0250),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0316, 0.0500),
        "Operações com Participantes": (0.0973, 0.0973, 0.0973),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVISC SISTEMA FIEP ASSISTIDO CD": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.8675, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.0500),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 0.0250),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.0250),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0250),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0000, 0.0302, 0.0500),
        "Operações com Participantes": (0.0022, 0.0022, 0.0022),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },

    # --- LOTE 2 (Planos 11 a 20) ---
    "PREVISC SISTEMA FIEP ATIVO": {  # Fronteira - Carteira 1
        "Renda Fixa CDI - tradicional": (0.4000, 0.4996, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0500, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Crédito Privado": (0.0000, 0.1000, 0.1000),
        "Renda Fixa Ativa": (0.0000, 0.0500, 0.0500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0500, 0.0500),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0500),
        "Renda Variável Ativo": (0.0000, 0.0309, 0.0500),
        "Investimento Exterior RV": (0.0000, 0.0191, 0.0500),
        "Investimento Exterior RF": (0.0000, 0.0500, 0.0500),
        "Operações com Participantes": (0.0504, 0.0504, 0.0504),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "LUNELLIPREV": {  # Fronteira - Mesmo Retorno
        "Renda Fixa CDI - tradicional": (0.2000, 0.2039, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0500, 0.1000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.1000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0500, 0.0500),
        "Renda Fixa Ativa": (0.0000, 0.0500, 0.0500),
        "Renda Fixa ALM": (0.3678, 0.3678, 0.3678),
        "Multimercado Estruturado": (0.0000, 0.0543, 0.1200),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0250, 0.0250, 0.1000),
        "Renda Variável Ativo": (0.0250, 0.0250, 0.1000),
        "Investimento Exterior RV": (0.0000, 0.0200, 0.0200),
        "Investimento Exterior RF": (0.0000, 0.0600, 0.0800),
        "Operações com Participantes": (0.0940, 0.0940, 0.0940),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "FIESCPREV": {  # Fronteira - Mesmo Risco
        "Renda Fixa CDI - tradicional": (0.3000, 0.3000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1493, 0.7000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.5500),
        "Renda Fixa Crédito Privado": (0.0000, 0.1490, 0.3500),
        "Renda Fixa Ativa": (0.0000, 0.0368, 0.0500),
        "Renda Fixa ALM": (0.2697, 0.2697, 0.2697),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0000),
        "Investimento Estruturado": (0.0079, 0.0079, 0.0079),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0176, 0.0500, 0.0500),
        "Operações com Participantes": (0.0228, 0.0228, 0.0228),
        "Operações Contratadas": (0.0144, 0.0144, 0.0144),
    },
    "FIESCPREV - SEMIMODERADO": {  # Fronteira - Carteira 4
        "Renda Fixa CDI - tradicional": (0.2000, 0.3000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 0.4000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.2500, 0.2500),
        "Renda Fixa Crédito Privado": (0.0000, 0.1500, 0.1500),
        "Renda Fixa Ativa": (0.0000, 0.0500, 0.0500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0800, 0.0800),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0800),
        "Renda Variável Ativo": (0.0000, 0.0706, 0.0800),
        "Investimento Exterior RV": (0.0000, 0.0094, 0.0800),
        "Investimento Exterior RF": (0.0000, 0.0706, 0.0800),
        "Operações com Participantes": (0.0195, 0.0195, 0.0195),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "FIESCPREV - MODERADO": {  # Fronteira - Carteira 2
        "Renda Fixa CDI - tradicional": (0.2000, 0.2097, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 0.2000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.1500, 0.2000),
        "Renda Fixa Crédito Privado": (0.0000, 0.2500, 0.2500),
        "Renda Fixa Ativa": (0.0000, 0.0500, 0.0500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.1200, 0.1200),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.1500),
        "Renda Variável Ativo": (0.0000, 0.1197, 0.1500),
        "Investimento Exterior RV": (0.0000, 0.0303, 0.0800),
        "Investimento Exterior RF": (0.0000, 0.0497, 0.0800),
        "Operações com Participantes": (0.0206, 0.0206, 0.0206),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "FIESCPREV - ARROJADO": {  # Fronteira - Carteira 4
        "Renda Fixa CDI - tradicional": (0.2000, 0.2000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 0.1500),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.1500),
        "Renda Fixa Crédito Privado": (0.0000, 0.3335, 0.4000),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.1500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.1007, 0.1007, 0.1200),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.3000),
        "Renda Variável Ativo": (0.0000, 0.2853, 0.3000),
        "Investimento Exterior RV": (0.0000, 0.0147, 0.0800),
        "Investimento Exterior RF": (0.0403, 0.0403, 0.0800),
        "Operações com Participantes": (0.0255, 0.0255, 0.0255),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "UNIVALIPREVIDENCIA": {  # Fronteira - Mesmo Risco
        "Renda Fixa CDI - tradicional": (0.3000, 0.3000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.1643, 0.7000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.5500),
        "Renda Fixa Crédito Privado": (0.0000, 0.1192, 0.3500),
        "Renda Fixa Ativa": (0.0000, 0.0283, 0.0500),
        "Renda Fixa ALM": (0.3141, 0.3141, 0.3141),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0000),
        "Investimento Estruturado": (0.0048, 0.0048, 0.0048),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0151, 0.0500, 0.0500),
        "Operações com Participantes": (0.0168, 0.0168, 0.0168),
        "Operações Contratadas": (0.0024, 0.0024, 0.0024),
    },
    "UNIVALIPREVIDENCIA MODERADO": {  # Fronteira - Carteira 4
        "Renda Fixa CDI - tradicional": (0.2000, 0.2955, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 0.4000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.2500, 0.2500),
        "Renda Fixa Crédito Privado": (0.0000, 0.1500, 0.1500),
        "Renda Fixa Ativa": (0.0000, 0.0500, 0.0500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0800, 0.0800),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0800),
        "Renda Variável Ativo": (0.0000, 0.0708, 0.0800),
        "Investimento Exterior RV": (0.0000, 0.0092, 0.0800),
        "Investimento Exterior RF": (0.0000, 0.0708, 0.0800),
        "Operações com Participantes": (0.0237, 0.0237, 0.0237),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "UNIVALIPREVIDENCIA ARROJADO": {  # Fronteira - Mesmo Risco
        "Renda Fixa CDI - tradicional": (0.2000, 0.2005, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 0.2000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.1500, 0.2000),
        "Renda Fixa Crédito Privado": (0.0000, 0.2500, 0.2500),
        "Renda Fixa Ativa": (0.0000, 0.0500, 0.0500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.1200, 0.1200),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.1500),
        "Renda Variável Ativo": (0.0000, 0.1366, 0.1500),
        "Investimento Exterior RV": (0.0000, 0.0134, 0.0800),
        "Investimento Exterior RF": (0.0000, 0.0666, 0.0800),
        "Operações com Participantes": (0.0129, 0.0129, 0.0129),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "INDUSTRIAPREV CONSERVADOR": {  # Fronteira - Carteira 2
        "Renda Fixa CDI - tradicional": (0.3000, 0.3000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.3376, 0.7000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.5500),
        "Renda Fixa Crédito Privado": (0.0000, 0.2585, 0.3500),
        "Renda Fixa Ativa": (0.0000, 0.0500, 0.0500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.0000),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.0000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0000),
        "Investimento Exterior RF": (0.0539, 0.0539, 0.0539),
        "Operações com Participantes": (0.0000, 0.0000, 0.0000),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },

    # --- LOTE 3 (Fronteiras 21 e 22 + ALMs BD + Planos 100% RF) ---
    "INDUSTRIAPREV MODERADO": {  # Fronteira - Carteira 4
        "Renda Fixa CDI - tradicional": (0.2000, 0.2000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 0.2000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.1500, 0.2000),
        "Renda Fixa Crédito Privado": (0.0000, 0.2500, 0.2500),
        "Renda Fixa Ativa": (0.0000, 0.0500, 0.0500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.0000, 0.1200, 0.1200),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.1500),
        "Renda Variável Ativo": (0.0000, 0.1500, 0.1500),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.0800),
        "Investimento Exterior RF": (0.0000, 0.0800, 0.0800),
        "Operações com Participantes": (0.0000, 0.0000, 0.0000),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "INDUSTRIAPREV ARROJADO": {  # Fronteira - Carteira 4
        "Renda Fixa CDI - tradicional": (0.2000, 0.2000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 0.1500),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 0.1500),
        "Renda Fixa Crédito Privado": (0.0000, 0.3452, 0.4000),
        "Renda Fixa Ativa": (0.0000, 0.0000, 0.1500),
        "Renda Fixa ALM": (0.0000, 0.0000, 0.0000),
        "Multimercado Estruturado": (0.1096, 0.1096, 0.1200),
        "Investimento Estruturado": (0.0000, 0.0000, 0.0000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.3000),
        "Renda Variável Ativo": (0.0000, 0.2832, 0.3000),
        "Investimento Exterior RV": (0.0000, 0.0168, 0.0800),
        "Investimento Exterior RF": (0.0452, 0.0452, 0.0800),
        "Operações com Participantes": (0.0000, 0.0000, 0.0000),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVISC SISTEMA FIEP ASSISTIDO BD": {  # ALM - Carteira Otimizada
        "Renda Fixa CDI - tradicional": (0.0000, 0.0882, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0160, 1.0000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0157, 1.0000),
        "Renda Fixa Ativa": (0.0000, 0.0192, 1.0000),
        "Renda Fixa ALM": (0.0000, 0.8511, 1.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.2000),
        "Investimento Estruturado": (0.0000, 0.0080, 0.2000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.7000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.7000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.1000),
        "Investimento Exterior RF": (0.0000, 0.0000, 0.1000),
        "Operações com Participantes": (0.0000, 0.0018, 0.1500),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "FIESCPREV SUBMASSA BD": {  # ALM - Carteira Otimizada
        "Renda Fixa CDI - tradicional": (0.0000, 0.1000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Ativa": (0.0000, 0.0000, 1.0000),
        "Renda Fixa ALM": (0.0000, 0.8987, 1.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.2000),
        "Investimento Estruturado": (0.0000, 0.0000, 0.2000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.7000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.7000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.1000),
        "Investimento Exterior RF": (0.0000, 0.0000, 0.1000),
        "Operações com Participantes": (0.0000, 0.0013, 0.1500),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVISC-SENAI-PI": {  # ALM - Carteira Otimizada
        "Renda Fixa CDI - tradicional": (0.0000, 0.1863, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0081, 1.0000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0072, 1.0000),
        "Renda Fixa Ativa": (0.0000, 0.0186, 1.0000),
        "Renda Fixa ALM": (0.0000, 0.7593, 1.0000),
        "Multimercado Estruturado": (0.0000, 0.0035, 0.2000),
        "Investimento Estruturado": (0.0000, 0.0000, 0.2000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.7000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.7000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.1000),
        "Investimento Exterior RF": (0.0000, 0.0129, 0.1000),
        "Operações com Participantes": (0.0000, 0.0041, 0.1500),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVISC SENAI-MA": {  # ALM - Carteira Otimizada
        "Renda Fixa CDI - tradicional": (0.0000, 0.1082, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0537, 1.0000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0008, 1.0000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0085, 1.0000),
        "Renda Fixa Ativa": (0.0000, 0.0645, 1.0000),
        "Renda Fixa ALM": (0.0000, 0.7047, 1.0000),
        "Multimercado Estruturado": (0.0000, 0.0127, 0.2000),
        "Investimento Estruturado": (0.0000, 0.0000, 0.2000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.7000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.7000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.1000),
        "Investimento Exterior RF": (0.0000, 0.0422, 0.1000),
        "Operações com Participantes": (0.0000, 0.0047, 0.1500),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "UNIVALIPREVIDENCIA - BD": {  # ALM - Carteira Otimizada
        "Renda Fixa CDI - tradicional": (0.0000, 0.5070, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Ativa": (0.0000, 0.0000, 1.0000),
        "Renda Fixa ALM": (0.0000, 0.4873, 1.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.2000),
        "Investimento Estruturado": (0.0000, 0.0049, 0.2000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.7000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.7000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.1000),
        "Investimento Exterior RF": (0.0000, 0.0000, 0.1000),
        "Operações com Participantes": (0.0000, 0.0008, 0.1500),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVISC-PGA": {  # PI 2027 - 100% Renda Fixa
        "Renda Fixa CDI - tradicional": (0.2000, 1.0000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Ativa": (0.0000, 0.0000, 1.0000),
        "Renda Fixa ALM": (0.0000, 0.0000, 1.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.2000),
        "Investimento Estruturado": (0.0000, 0.0000, 0.2000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.7000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.7000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.1000),
        "Investimento Exterior RF": (0.0000, 0.0000, 0.1000),
        "Operações com Participantes": (0.0000, 0.0000, 0.1500),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVISC-FIESC": {  # PI 2027 - 100% Renda Fixa Caixa
        "Renda Fixa CDI - tradicional": (0.2000, 1.0000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Ativa": (0.0000, 0.0000, 1.0000),
        "Renda Fixa ALM": (0.0000, 0.0000, 1.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.2000),
        "Investimento Estruturado": (0.0000, 0.0000, 0.2000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.7000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.7000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.1000),
        "Investimento Exterior RF": (0.0000, 0.0000, 0.1000),
        "Operações com Participantes": (0.0000, 0.0000, 0.1500),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
    "PREVISC-FECOMERCIO SESC SC": {  # PI 2027 - 100% Renda Fixa Caixa
        "Renda Fixa CDI - tradicional": (0.2000, 1.0000, 1.0000),
        "Renda Fixa Caixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado Tradicional": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Crédito Privado": (0.0000, 0.0000, 1.0000),
        "Renda Fixa Ativa": (0.0000, 0.0000, 1.0000),
        "Renda Fixa ALM": (0.0000, 0.0000, 1.0000),
        "Multimercado Estruturado": (0.0000, 0.0000, 0.2000),
        "Investimento Estruturado": (0.0000, 0.0000, 0.2000),
        "Renda Variável Passivo": (0.0000, 0.0000, 0.7000),
        "Renda Variável Ativo": (0.0000, 0.0000, 0.7000),
        "Investimento Exterior RV": (0.0000, 0.0000, 0.1000),
        "Investimento Exterior RF": (0.0000, 0.0000, 0.1000),
        "Operações com Participantes": (0.0000, 0.0000, 0.1500),
        "Operações Contratadas": (0.0000, 0.0000, 0.0000),
    },
}

# Premissas Aditus Cenário Base Anualizado 5 anos (2027-2031)
ESTRATEGIAS_RISCO = {
    "RF - Caixa": (0.0025, 0.1007, "RF - Caixa"),
    "RF - Ativa IPCA": (0.0150, 0.1062, "RF - RF Ativa"),
    "RF - Caixa Crédito Privado": (0.0048, 0.1034, "RF - Caixa Crédito Privado"),
    "RF - Crédito Privado HG IPCA": (0.0286, 0.1172, "RF - Crédito Privado HG IPCA"),
    "RF - Crédito Privado Tradicional": (0.0191, 0.1062, "RF - Crédito Privado Tradicional"),
    "RF - Crédito Privado HG": (0.0286, 0.1172, "RF - Crédito Privado Tradicional"),
    "RF - RF Ativa": (0.0150, 0.1062, "RF - RF Ativa"),
    "RF ALM": (0.0126, 0.1100, "RF ALM"),
    "RV - Ibovespa Ativo": (0.2400, 0.1645, "RV - Ibovespa Ativo"),
    "RV - Ibovespa Passivo": (0.2200, 0.1417, "RV - Ibovespa Passivo"),
    "EST - MM Estruturados": (0.0520, 0.1172, "EST - MM Estruturados"),
    "EST - FIP Estruturados": (0.0126, 0.1058, "EST - FIP Estruturados"),
    "EXT - Renda Fixa (com hedge)": (0.0250, 0.1139, "EXT - Renda Fixa (com hedge)"),
    "EXT - Renda Variável (sem hedge)": (0.2000, 0.1259, "EXT - Renda Variável (sem hedge)"),
    "Empréstimos": (0.0136, 0.0900, "Empréstimos"),
}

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
    """Retorna a política por segmento do plano selecionado ou ponderada pelo PL."""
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


def _obter_limites_mandato(df_plano: pd.DataFrame) -> tuple[dict, list, int, int]:
    """
    Obtém (min, obj, max) por Mandato Aditus e limites conjuntos para o(s) plano(s) filtrado(s).
    """
    planos_presentes = df_plano["plano_xml"].dropna().unique().tolist()
    qtd_total = len(planos_presentes)
    planos_com_pi = [p for p in planos_presentes if p in POLITICAS_MANDATOS_2027]

    if not planos_com_pi:
        return {}, [], 0, qtd_total

    if len(planos_presentes) == 1 and len(planos_com_pi) == 1:
        p_unico = planos_com_pi[0]
        return POLITICAS_MANDATOS_2027[p_unico], LIMITES_CONJUNTOS_2027.get(p_unico, []), 1, 1

    df_sub = df_plano[df_plano["plano_xml"].isin(planos_com_pi)]
    pl_por_plano = df_sub.groupby("plano_xml")["financeiro"].sum()
    pl_total = pl_por_plano.sum()
    if pl_total <= 0:
        return {}, [], 0, qtd_total

    mandatos_nomes = [m for _, m, _ in ATIVOS_MANDATOS_ORDEM]
    acum = {m: [0.0, 0.0, 0.0] for m in dict.fromkeys(mandatos_nomes)}

    for plano, pl in pl_por_plano.items():
        w = pl / pl_total
        pol_m = POLITICAS_MANDATOS_2027[plano]
        for m in acum:
            mn, obj, mx = pol_m.get(m, (0.0, 0.0, 0.0))
            acum[m][0] += w * mn
            acum[m][1] += w * obj
            acum[m][2] += w * mx

    return {m: tuple(v) for m, v in acum.items()}, [], len(planos_com_pi), qtd_total


def montar_enquadramento_ativos(df_plano: pd.DataFrame) -> tuple[pd.DataFrame, int, int]:
    """
    Monta a Tabela de Enquadramento e Excedente Financeiro por Ativo,
    repetindo as mesmas colunas da tabela por Segmento e validando limites conjuntos.
    """
    pl_plano = float(df_plano["financeiro"].sum())
    pol_mandatos, lim_conjuntos, qtd_com_pi, qtd_total = _obter_limites_mandato(df_plano)
    tem_pi = len(pol_mandatos) > 0

    aloc_ativo = df_plano.groupby("Ativo_Filtro")["financeiro"].sum().to_dict()

    ativos_por_mandato = {}
    for ativo, mandato, _ in ATIVOS_MANDATOS_ORDEM:
        ativos_por_mandato.setdefault(mandato, []).append(ativo)

    soma_mandato = {
        m: sum(aloc_ativo.get(a, 0.0) for a in lista_a)
        for m, lista_a in ativos_por_mandato.items()
    }

    alerta_conjunto_por_mandato = {}
    for nome_grp, lista_m, max_conj in lim_conjuntos:
        pct_grp = sum(soma_mandato.get(m, 0.0) for m in lista_m) / pl_plano if pl_plano > 0 else 0.0
        if pct_grp > max_conj + 1e-4:
            for m in lista_m:
                alerta_conjunto_por_mandato[m] = f"{nome_grp}: {pct_grp*100:.1f}% > {max_conj*100:.0f}%"

    linhas = []
    ativos_catalogados = set()

    for ativo, mandato, seg in ATIVOS_MANDATOS_ORDEM:
        ativos_catalogados.add(ativo)
        val_atual = float(aloc_ativo.get(ativo, 0.0))
        pct_atual = (val_atual / pl_plano) if pl_plano > 0 else 0.0
        leg = LIMITE_LEGAL_4994.get(seg, 1.0)

        if not tem_pi:
            linhas.append({
                "Ativo": ativo,
                "Mandato PI": mandato,
                "Segmento": seg,
                "Atual (R$)": val_atual,
                "Atual (%)": pct_atual * 100,
                "Mínimo PI (%)": np.nan,
                "Objetivo PI 2027 (%)": np.nan,
                "Máximo PI (%)": np.nan,
                "Limite Legal 4.994 (%)": leg * 100,
                "Desvio vs Obj (p.p.)": np.nan,
                "Excedente / Necessidade (R$)": np.nan,
                "Status": "⏳ Aguardando PDF PI",
            })
            continue

        mn_m, obj_m, mx_m = pol_mandatos.get(mandato, (0.0, 0.0, 0.0))
        lista_irmas = ativos_por_mandato[mandato]
        val_mandato = soma_mandato[mandato]
        pct_mandato = (val_mandato / pl_plano) if pl_plano > 0 else 0.0

        if len(lista_irmas) > 1:
            peso_no_mandato = (val_atual / val_mandato) if val_mandato > 0 else (1.0 / len(lista_irmas))
            obj_ativo = obj_m * peso_no_mandato
            sufixo_conj = f" (Mandato: {pct_mandato*100:.1f}%)"
        else:
            obj_ativo = obj_m
            sufixo_conj = ""

        desvio_pp = (pct_atual - obj_ativo) * 100
        excedente_rs = val_atual - (pl_plano * obj_ativo)

        # Distingue: (a) mandato vedado (0/0), (b) mandato travado na otimização (Mín == Máx > 0), (c) banda normal
        mandato_vedado = (mx_m < 1e-6)
        mandato_travado = (not mandato_vedado) and (abs(mx_m - mn_m) < 1e-6)

        if mandato_vedado and pct_mandato > 1e-4:
            status = f"⚠️ Desenquadrado{sufixo_conj}"
        elif mandato_travado:
            if pct_mandato > leg + 1e-4:
                status = f"⚠️ Desenquadrado (Acima Legal){sufixo_conj}"
            elif abs(pct_mandato - obj_m) > 0.05:
                status = f"🟡 Atenção (>5 p.p. do Obj){sufixo_conj}"
            else:
                status = "✅ Enquadrado"
        elif pct_mandato < mn_m - 1e-4 or pct_mandato > mx_m + 1e-4:
            status = f"⚠️ Desenquadrado{sufixo_conj}"
        elif mandato in alerta_conjunto_por_mandato and pct_atual > 0:
            status = f"⚠️ Desenquadrado ({alerta_conjunto_por_mandato[mandato]})"
        elif abs(pct_mandato - obj_m) > 0.05:
            status = f"🟡 Atenção (>5 p.p. do Obj){sufixo_conj}"
        else:
            status = "✅ Enquadrado"

        linhas.append({
            "Ativo": ativo,
            "Mandato PI": mandato,
            "Segmento": seg,
            "Atual (R$)": val_atual,
            "Atual (%)": pct_atual * 100,
            "Mínimo PI (%)": mn_m * 100,
            "Objetivo PI 2027 (%)": obj_ativo * 100,
            "Máximo PI (%)": mx_m * 100,
            "Limite Legal 4.994 (%)": leg * 100,
            "Desvio vs Obj (p.p.)": desvio_pp,
            "Excedente / Necessidade (R$)": excedente_rs,
            "Status": status,
        })

    for ativo_extra, val_extra in aloc_ativo.items():
        if ativo_extra not in ativos_catalogados and val_extra > 0:
            pct_extra = (val_extra / pl_plano) if pl_plano > 0 else 0.0
            linhas.append({
                "Ativo": ativo_extra,
                "Mandato PI": "Não mapeado",
                "Segmento": "-",
                "Atual (R$)": float(val_extra),
                "Atual (%)": pct_extra * 100,
                "Mínimo PI (%)": np.nan,
                "Objetivo PI 2027 (%)": np.nan,
                "Máximo PI (%)": np.nan,
                "Limite Legal 4.994 (%)": np.nan,
                "Desvio vs Obj (p.p.)": np.nan,
                "Excedente / Necessidade (R$)": np.nan,
                "Status": "⚠️ Sem Mandato PI",
            })

    return pd.DataFrame(linhas), qtd_com_pi, qtd_total


def calcular_risco_carteira(df_plano: pd.DataFrame) -> tuple[float, float, pd.DataFrame]:
    """Calcula a volatilidade matricial (Aditus) e o retorno esperado (5 anos) da carteira atual."""
    total = df_plano["financeiro"].sum()
    if total <= 0:
        return 0.0, 0.0, pd.DataFrame()

    df_est = df_plano.groupby("Estratégia", as_index=False)["financeiro"].sum()
    df_est["Peso"] = df_est["financeiro"] / total

    df_est["Vol. Individual"] = df_est["Estratégia"].map(lambda e: ESTRATEGIAS_RISCO.get(e, (0.0, 0.0, None))[0])
    df_est["Retorno Esperado"] = df_est["Estratégia"].map(lambda e: ESTRATEGIAS_RISCO.get(e, (0.0, 0.0, None))[1])
    df_est["Grupo Corr"] = df_est["Estratégia"].map(lambda e: ESTRATEGIAS_RISCO.get(e, (0.0, 0.0, None))[2])

    ret_carteira = (df_est["Peso"] * df_est["Retorno Esperado"]).sum()

    corr_df = _get_corr_matrix()
    w_vol = pd.Series(0.0, index=_CORR_ORDEM)
    for _, r in df_est.iterrows():
        grp = r["Grupo Corr"]
        if grp in w_vol.index:
            w_vol[grp] += r["Peso"] * r["Vol. Individual"]

    v = w_vol.values
    var_port = float(v @ corr_df.values @ v.T)
    vol_port = float(np.sqrt(max(var_port, 0.0)))

    df_det = df_est[["Estratégia", "financeiro", "Peso", "Vol. Individual", "Retorno Esperado"]].sort_values("financeiro", ascending=False)
    return vol_port, ret_carteira, df_det