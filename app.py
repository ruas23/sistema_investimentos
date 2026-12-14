import html
import io
import os
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from parser_xml import parse_anbima_xmls
from parser_erp import parse_erp_posicao
from cadastro_ativos import classificar_posicoes, MODALIDADES_ORDEM
from politicas_2027 import (
    SEGMENTOS_ORDEM,
    ATIVOS_MANDATOS_ORDEM,
    obter_politica_plano,
    calcular_risco_carteira,
    montar_enquadramento_ativos,
)
from loader_rede import buscar_arquivos_por_data
from tema_previsc import aplicar_tema_previsc, render_cabecalho, CORES_SEGMENTO

st.set_page_config(
    page_title="Sistema de Investimentos - PREVISC",
    page_icon="📊",
    layout="wide",
)

aplicar_tema_previsc()
render_cabecalho("PREVISC — Sistema de Investimentos")

if "xml_uploader_key" not in st.session_state:
    st.session_state.xml_uploader_key = 0
if "rede_xml_paths" not in st.session_state:
    st.session_state.rede_xml_paths = []
if "rede_erp_path" not in st.session_state:
    st.session_state.rede_erp_path = None
if "rede_msg" not in st.session_state:
    st.session_state.rede_msg = ""


@st.cache_data(show_spinner="Lendo XMLs dos planos...")
def carregar_xmls_cached(itens: tuple):
    fontes = []
    for item in itens:
        if item[0] == "path":
            fontes.append(item[1])
        else:
            buf = io.BytesIO(item[2])
            buf.name = item[1]
            fontes.append(buf)
    return parse_anbima_xmls(fontes)


@st.cache_data(show_spinner="Lendo relatório do ERP (PDF/Excel)...")
def carregar_erp_cached(item: tuple):
    if item[0] == "path":
        fonte = item[1]
    else:
        fonte = io.BytesIO(item[2])
        fonte.name = item[1]
    return parse_erp_posicao(fonte)


def _fmt_rs_br(v: float) -> str:
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def _fmt_pct_br(p: float) -> str:
    return f"{p:.2f}%".replace(".", ",")


def montar_dados_plano_ativo(
    df_filt: pd.DataFrame,
    df_plano: pd.DataFrame,
    disposicao: str = "ativos_linhas",
    modo_celula: str = "separado",
    agrupar_ntnb: bool = True,
    ocultar_zerados: bool = True,
) -> tuple[dict, pd.DataFrame]:
    """
    Prepara os dados da tabela Plano x Ativo em R$ e % sobre o Patrimônio Total do Plano,
    mantendo o Patrimônio Total isolado no rodapé (<tfoot>) para ficar sempre fixo como última linha.
    Retorna (spec_html, df_excel_numerico).
    """
    if df_filt.empty or df_plano.empty:
        return {}, pd.DataFrame()

    df_f = df_filt.copy()
    col_ativo = "Ativo_Filtro" if agrupar_ntnb else "Nome do Ativo"
    if not agrupar_ntnb:
        df_f[col_ativo] = df_f["Nome do Ativo"].fillna(df_f["isin"])

    pl_por_plano = df_plano.groupby("plano_xml")["financeiro"].sum()
    planos_ord = sorted(pl_por_plano.index.tolist())
    ordem_oficial = [a for a, _, _ in ATIVOS_MANDATOS_ORDEM]
    mapa_seg = {a: s for a, _, s in ATIVOS_MANDATOS_ORDEM}

    # --- MODO 3: LISTA POR PLANO (1ª Coluna = Plano, Ativos nas linhas, Total fixo na última linha) ---
    if disposicao == "lista_plano":
        body_rows = []
        excel_rows = []
        soma_geral_exibida = 0.0
        pl_geral = float(pl_por_plano.sum())

        for plano in planos_ord:
            pl_p = float(pl_por_plano[plano])
            sub = df_f[df_f["plano_xml"] == plano]
            aloc = sub.groupby(col_ativo)["financeiro"].sum().to_dict()
            seg_sub = sub.groupby(col_ativo)["Segmento"].first().to_dict()

            if not ocultar_zerados and agrupar_ntnb:
                ativos_iter = list(dict.fromkeys(ordem_oficial + list(aloc.keys())))
            else:
                ativos_iter = [a for a in ordem_oficial if a in aloc] + [
                    a for a in sorted(aloc.keys()) if a not in ordem_oficial
                ]

            for a in ativos_iter:
                val = float(aloc.get(a, 0.0))
                if ocultar_zerados and abs(val) < 0.005:
                    continue
                soma_geral_exibida += val
                pct = (val / pl_p * 100.0) if pl_p > 0 else 0.0
                seg_nome = seg_sub.get(a, mapa_seg.get(a, "-"))
                body_rows.append([
                    (plano, plano, "left"),
                    (a, a, "left"),
                    (seg_nome, seg_nome, "left"),
                    (_fmt_rs_br(val), val, "right"),
                    (_fmt_pct_br(pct), pct, "right"),
                ])
                excel_rows.append({
                    "Plano": plano,
                    "Ativo": a,
                    "Segmento": seg_nome,
                    "Valor (R$)": val,
                    "% do Patrimônio do Plano": pct,
                })

        foot_rows = []
        if abs(pl_geral - soma_geral_exibida) > 0.05:
            pct_sub = (soma_geral_exibida / pl_geral * 100.0) if pl_geral > 0 else 0.0
            foot_rows.append({
                "classe": "foot-sub",
                "cells": [
                    ("Subtotal (Ativos Filtrados)", "left"),
                    ("-", "left"),
                    ("-", "left"),
                    (_fmt_rs_br(soma_geral_exibida), "right"),
                    (_fmt_pct_br(pct_sub), "right"),
                ],
            })
            excel_rows.append({
                "Plano": "Subtotal (Ativos Filtrados)",
                "Ativo": "-",
                "Segmento": "-",
                "Valor (R$)": soma_geral_exibida,
                "% do Patrimônio do Plano": pct_sub,
            })

        rotulo_tot = "PATRIMÔNIO TOTAL DO PLANO" if len(planos_ord) == 1 else "PATRIMÔNIO TOTAL DOS PLANOS"
        resumo_alvo = planos_ord[0] if len(planos_ord) == 1 else f"{len(planos_ord)} planos"
        foot_rows.append({
            "classe": "foot-total",
            "cells": [
                (rotulo_tot, "left"),
                (resumo_alvo, "left"),
                ("TOTAL", "left"),
                (_fmt_rs_br(pl_geral), "right"),
                ("100,00%" if pl_geral > 0 else "0,00%", "right"),
            ],
        })
        excel_rows.append({
            "Plano": rotulo_tot,
            "Ativo": resumo_alvo,
            "Segmento": "TOTAL",
            "Valor (R$)": pl_geral,
            "% do Patrimônio do Plano": 100.0 if pl_geral > 0 else 0.0,
        })

        spec = {
            "multi_header": False,
            "headers_lvl1": [
                {"label": "Plano", "type": "text", "align": "left"},
                {"label": "Ativo", "type": "text", "align": "left"},
                {"label": "Segmento", "type": "text", "align": "left"},
                {"label": "Valor (R$)", "type": "num", "align": "right"},
                {"label": "% PL do Plano", "type": "num", "align": "right"},
            ],
            "body_rows": body_rows,
            "foot_rows": foot_rows,
        }
        return spec, pd.DataFrame(excel_rows)

    # --- MODOS MATRICIAIS (Pivot: Ativo x Plano) ---
    piv = df_f.pivot_table(
        index=col_ativo,
        columns="plano_xml",
        values="financeiro",
        aggfunc="sum",
        fill_value=0.0,
    ).reindex(columns=planos_ord, fill_value=0.0)

    if not ocultar_zerados and agrupar_ntnb:
        todos_ativos = list(dict.fromkeys(ordem_oficial + list(piv.index)))
        piv = piv.reindex(todos_ativos, fill_value=0.0)
    else:
        ativos_presentes = [a for a in ordem_oficial if a in piv.index] + [
            a for a in sorted(piv.index) if a not in ordem_oficial
        ]
        piv = piv.reindex(ativos_presentes, fill_value=0.0)
        if ocultar_zerados:
            piv = piv.loc[piv.abs().sum(axis=1) > 0.005]

    soma_filtrada = piv.sum(axis=0)
    tem_filtro_parcial = bool(((pl_por_plano.reindex(planos_ord) - soma_filtrada).abs() > 0.05).any())

    if disposicao == "ativos_linhas":
        nome_idx = "Ativo"
        rotulo_rodape = "PATRIMÔNIO TOTAL DO PLANO"
        piv_body = piv.copy()
        pl_cols = pl_por_plano.reindex(planos_ord).copy()

        if len(planos_ord) > 1:
            piv_body["CONSOLIDADO"] = piv_body.sum(axis=1)
            pl_cols["CONSOLIDADO"] = float(pl_por_plano.sum())

        pct_body = piv_body.div(pl_cols.replace(0, np.nan), axis=1).fillna(0.0) * 100.0

        sub_val_series = piv_body.sum(axis=0) if tem_filtro_parcial else None
        sub_pct_series = (
            sub_val_series.div(pl_cols.replace(0, np.nan)).fillna(0.0) * 100.0
            if tem_filtro_parcial
            else None
        )
        tot_val_series = pl_cols
        tot_pct_series = pd.Series(
            [100.0 if v > 0 else 0.0 for v in pl_cols.values],
            index=pl_cols.index,
        )

    else:
        # 1ª Coluna = Planos | Colunas = Ativos | Última linha fixa = PATRIMÔNIO TOTAL
        nome_idx = "Plano"
        rotulo_rodape = "PATRIMÔNIO TOTAL"
        piv_body = piv.T.copy()
        pl_rows = pl_por_plano.reindex(planos_ord).copy()

        if tem_filtro_parcial:
            piv_body["Subtotal (Filtrado)"] = piv_body.sum(axis=1)

        piv_body["PATRIMÔNIO TOTAL DO PLANO"] = pl_rows
        pct_body = piv_body.div(pl_rows.replace(0, np.nan), axis=0).fillna(0.0) * 100.0

        sub_val_series = None
        sub_pct_series = None
        tot_val_series = piv_body.sum(axis=0)
        pl_total_soma = float(pl_rows.sum())
        tot_pct_series = (
            tot_val_series / pl_total_soma * 100.0
            if pl_total_soma > 0
            else pd.Series(0.0, index=piv_body.columns)
        )

    # DataFrame numérico completo para exportação Excel (com total na última linha)
    piv_val_full = piv_body.copy()
    piv_pct_full = pct_body.copy()
    if sub_val_series is not None:
        piv_val_full.loc["Subtotal (Ativos Filtrados)"] = sub_val_series
        piv_pct_full.loc["Subtotal (Ativos Filtrados)"] = sub_pct_series
    piv_val_full.loc[rotulo_rodape] = tot_val_series
    piv_pct_full.loc[rotulo_rodape] = tot_pct_series
    piv_val_full.index.name = nome_idx
    piv_pct_full.index.name = nome_idx

    if modo_celula in ("separado", "compacto"):
        dados_mi = {}
        for col in piv_val_full.columns:
            dados_mi[(col, "Valor (R$)")] = piv_val_full[col]
            dados_mi[(col, "% PL")] = piv_pct_full[col]
        df_excel = pd.DataFrame(dados_mi, index=piv_val_full.index)
    elif modo_celula == "apenas_rs":
        df_excel = piv_val_full
    else:
        df_excel = piv_pct_full

    cols_grupos = list(piv_body.columns)

    if modo_celula == "separado":
        body_rows = []
        for idx_lbl in piv_body.index:
            row_cells = [(str(idx_lbl), str(idx_lbl), "left")]
            for col in cols_grupos:
                v = float(piv_body.loc[idx_lbl, col])
                p = float(pct_body.loc[idx_lbl, col])
                row_cells.append((_fmt_rs_br(v), v, "right"))
                row_cells.append((_fmt_pct_br(p), p, "right"))
            body_rows.append(row_cells)

        foot_rows = []
        if sub_val_series is not None:
            sub_cells = [("Subtotal (Ativos Filtrados)", "left")]
            for col in cols_grupos:
                sub_cells.append((_fmt_rs_br(float(sub_val_series[col])), "right"))
                sub_cells.append((_fmt_pct_br(float(sub_pct_series[col])), "right"))
            foot_rows.append({"classe": "foot-sub", "cells": sub_cells})

        tot_cells = [(rotulo_rodape, "left")]
        for col in cols_grupos:
            tot_cells.append((_fmt_rs_br(float(tot_val_series[col])), "right"))
            tot_cells.append((_fmt_pct_br(float(tot_pct_series[col])), "right"))
        foot_rows.append({"classe": "foot-total", "cells": tot_cells})

        headers_lvl2 = []
        for _ in cols_grupos:
            headers_lvl2.append({"label": "Valor (R$)", "type": "num", "align": "right"})
            headers_lvl2.append({"label": "% PL", "type": "num", "align": "right"})

        spec = {
            "multi_header": True,
            "idx_label": nome_idx,
            "col_groups": cols_grupos,
            "headers_lvl2": headers_lvl2,
            "body_rows": body_rows,
            "foot_rows": foot_rows,
        }
        return spec, df_excel

    # Modos de 1 nível de cabeçalho: compacto, apenas_rs, apenas_pct
    headers_lvl1 = [{"label": nome_idx, "type": "text", "align": "left"}]
    for col in cols_grupos:
        headers_lvl1.append({"label": str(col), "type": "num", "align": "right"})

    def _celula_unica(v: float, p: float, eh_rodape: bool, nome_col: str) -> str:
        if modo_celula == "apenas_rs":
            return _fmt_rs_br(v)
        if modo_celula == "apenas_pct":
            return _fmt_pct_br(p)
        if abs(v) < 0.005 and not eh_rodape and nome_col != "PATRIMÔNIO TOTAL DO PLANO":
            return "-"
        return f"{_fmt_rs_br(v)} ({_fmt_pct_br(p)})"

    body_rows = []
    for idx_lbl in piv_body.index:
        row_cells = [(str(idx_lbl), str(idx_lbl), "left")]
        for col in cols_grupos:
            v = float(piv_body.loc[idx_lbl, col])
            p = float(pct_body.loc[idx_lbl, col])
            sort_val = p if modo_celula == "apenas_pct" else v
            row_cells.append((_celula_unica(v, p, False, str(col)), sort_val, "right"))
        body_rows.append(row_cells)

    foot_rows = []
    if sub_val_series is not None:
        sub_cells = [("Subtotal (Ativos Filtrados)", "left")]
        for col in cols_grupos:
            sub_cells.append(
                (_celula_unica(float(sub_val_series[col]), float(sub_pct_series[col]), True, str(col)), "right")
            )
        foot_rows.append({"classe": "foot-sub", "cells": sub_cells})

    tot_cells = [(rotulo_rodape, "left")]
    for col in cols_grupos:
        tot_cells.append(
            (_celula_unica(float(tot_val_series[col]), float(tot_pct_series[col]), True, str(col)), "right")
        )
    foot_rows.append({"classe": "foot-total", "cells": tot_cells})

    spec = {
        "multi_header": False,
        "headers_lvl1": headers_lvl1,
        "body_rows": body_rows,
        "foot_rows": foot_rows,
    }
    return spec, df_excel


def gerar_html_tabela_rodape_fixo(spec: dict, max_height_px: int = 650) -> tuple[str, int]:
    """
    Renderiza tabela HTML/CSS/JS com:
    - Cabeçalho fixo no topo (sticky top) e ordenação clicável nas colunas;
    - 1ª coluna fixa à esquerda (sticky left);
    - Linha de Patrimônio Total fixa como última linha da tabela (<tfoot> sticky bottom),
      permanecendo sempre no final tanto na rolagem vertical quanto ao ordenar qualquer coluna.
    """
    multi = spec.get("multi_header", False)
    body_rows = spec.get("body_rows", [])
    foot_rows = spec.get("foot_rows", [])
    tem_subtotal = len(foot_rows) > 1

    thead_parts = ["<thead>"]
    if multi:
        idx_lbl = html.escape(str(spec["idx_label"]))
        thead_parts.append('<tr class="hdr-lvl1">')
        thead_parts.append(
            f'<th class="sticky-col corner-top sortable" rowspan="2" data-col-idx="0" data-type="text">'
            f'{idx_lbl} <span class="sort-ind">⇅</span></th>'
        )
        for grp in spec["col_groups"]:
            g_esc = html.escape(str(grp))
            cls_dest = " grp-consolidado" if str(grp) in ("CONSOLIDADO", "PATRIMÔNIO TOTAL DO PLANO") else ""
            thead_parts.append(f'<th colspan="2" class="grp-hdr{cls_dest}">{g_esc}</th>')
        thead_parts.append("</tr>")

        thead_parts.append('<tr class="hdr-lvl2">')
        for i, h2 in enumerate(spec["headers_lvl2"], start=1):
            lbl_esc = html.escape(h2["label"])
            thead_parts.append(
                f'<th class="sub-hdr sortable align-{h2["align"]}" data-col-idx="{i}" data-type="{h2["type"]}">'
                f'{lbl_esc} <span class="sort-ind">⇅</span></th>'
            )
        thead_parts.append("</tr>")
    else:
        thead_parts.append('<tr class="hdr-single">')
        for i, h1 in enumerate(spec["headers_lvl1"]):
            lbl_esc = html.escape(h1["label"])
            cls_sticky = "sticky-col corner-top " if i == 0 else ""
            thead_parts.append(
                f'<th class="{cls_sticky}sortable align-{h1["align"]}" data-col-idx="{i}" data-type="{h1["type"]}">'
                f'{lbl_esc} <span class="sort-ind">⇅</span></th>'
            )
        thead_parts.append("</tr>")
    thead_parts.append("</thead>")

    tbody_parts = ["<tbody>"]
    for r_idx, row in enumerate(body_rows):
        tbody_parts.append(f'<tr data-orig-idx="{r_idx}">')
        for c_idx, (disp_txt, sort_val, align) in enumerate(row):
            disp_esc = html.escape(str(disp_txt))
            sort_esc = html.escape(str(sort_val))
            cls_sticky = "sticky-col " if c_idx == 0 else ""
            tbody_parts.append(
                f'<td class="{cls_sticky}align-{align}" data-sort="{sort_esc}">{disp_esc}</td>'
            )
        tbody_parts.append("</tr>")
    tbody_parts.append("</tbody>")

    tfoot_parts = ["<tfoot>"]
    for f_row in foot_rows:
        f_cls = f_row["classe"]
        if f_cls == "foot-sub" and tem_subtotal:
            f_cls += " foot-sub-offset"
        tfoot_parts.append(f'<tr class="{f_cls}">')
        for c_idx, (disp_txt, align) in enumerate(f_row["cells"]):
            disp_esc = html.escape(str(disp_txt))
            cls_sticky = "sticky-col " if c_idx == 0 else ""
            tfoot_parts.append(f'<td class="{cls_sticky}align-{align}">{disp_esc}</td>')
        tfoot_parts.append("</tr>")
    tfoot_parts.append("</tfoot>")

    hdr_px = 68 if multi else 40
    body_px = len(body_rows) * 35
    foot_px = len(foot_rows) * 38
    estimado_px = hdr_px + body_px + foot_px + 28
    altura_container = min(max_height_px, max(180, estimado_px))
    altura_iframe = altura_container + 12

    html_completo = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    font-family: "Source Sans Pro", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 13.5px;
    color: #31333F;
    background: transparent;
  }}
  .table-wrap {{
    width: 100%;
    max-height: {max_height_px}px;
    overflow: auto;
    border: 1px solid #DCE3E4;
    border-radius: 8px;
    background: #FFFFFF;
  }}
  table {{
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
  }}
  th, td {{
    padding: 7px 12px;
    border-bottom: 1px solid #EAEFEF;
    border-right: 1px solid #F0F4F4;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }}
  .align-left {{ text-align: left; }}
  .align-right {{ text-align: right; }}

  /* Cabeçalho fixo no topo */
  thead th {{
    background-color: #F3F6F6;
    color: #36494B;
    font-weight: 600;
    position: sticky;
    z-index: 20;
    user-select: none;
  }}
  thead tr.hdr-single th {{
    top: 0;
    height: 38px;
    border-bottom: 2px solid #61ADA8;
  }}
  thead tr.hdr-lvl1 th.grp-hdr {{
    top: 0;
    height: 34px;
    text-align: center;
    background-color: #EAF0F0;
    color: #2F4244;
    border-bottom: 1px solid #D2DEDE;
  }}
  thead tr.hdr-lvl1 th.grp-consolidado {{
    background-color: #DCECEB;
    color: #004D33;
  }}
  thead tr.hdr-lvl2 th.sub-hdr {{
    top: 34px;
    height: 32px;
    font-size: 12.5px;
    border-bottom: 2px solid #61ADA8;
  }}
  th.sortable {{ cursor: pointer; }}
  th.sortable:hover {{ background-color: #E4EEEE !important; }}
  .sort-ind {{
    font-size: 11px;
    color: #7E9698;
    margin-left: 4px;
  }}
  th.sorted-asc .sort-ind, th.sorted-desc .sort-ind {{
    color: #007744;
    font-weight: 700;
  }}

  /* 1ª Coluna fixa à esquerda */
  .sticky-col {{
    position: sticky;
    left: 0;
    border-right: 2px solid #DCE5E5;
  }}
  thead th.corner-top {{
    top: 0;
    left: 0;
    z-index: 40;
    background-color: #E8EFEF;
    border-bottom: 2px solid #61ADA8;
  }}
  tbody td {{
    background-color: #FFFFFF;
  }}
  tbody td.sticky-col {{
    z-index: 10;
    background-color: #FFFFFF;
    font-weight: 500;
    color: #2F4244;
  }}
  tbody tr:nth-child(even) td,
  tbody tr:nth-child(even) td.sticky-col {{
    background-color: #FAFDFC;
  }}
  tbody tr:hover td,
  tbody tr:hover td.sticky-col {{
    background-color: #EFF7F6;
  }}

  /* Rodapé fixo como última linha da tabela (sticky bottom) */
  tfoot tr.foot-total td {{
    position: sticky;
    bottom: 0;
    height: 38px;
    z-index: 25;
    background-color: #E6F2F1;
    color: #004D33;
    font-weight: 700;
    border-top: 2px solid #61ADA8;
    border-bottom: none;
  }}
  tfoot tr.foot-total td.sticky-col {{
    left: 0;
    z-index: 45;
    background-color: #DCECEB;
  }}
  tfoot tr.foot-sub td {{
    position: sticky;
    bottom: 0;
    height: 34px;
    z-index: 24;
    background-color: #F2F6F6;
    color: #36494B;
    font-weight: 600;
    border-top: 1px solid #C8D6D6;
  }}
  tfoot tr.foot-sub.foot-sub-offset td {{
    bottom: 38px;
  }}
  tfoot tr.foot-sub td.sticky-col {{
    left: 0;
    z-index: 44;
    background-color: #EAEFEF;
  }}
</style>
</head>
<body>
<div class="table-wrap" id="wrap">
  <table id="matriz">
    {''.join(thead_parts)}
    {''.join(tbody_parts)}
    {''.join(tfoot_parts)}
  </table>
</div>
<script>
(function() {{
  const table = document.getElementById('matriz');
  const tbody = table.querySelector('tbody');
  const headers = table.querySelectorAll('th.sortable');
  let curCol = -1;
  let curDir = 0;

  headers.forEach(th => {{
    th.addEventListener('click', () => {{
      const colIdx = parseInt(th.getAttribute('data-col-idx'), 10);
      const colType = th.getAttribute('data-type');

      if (curCol !== colIdx) {{
        curCol = colIdx;
        curDir = (colType === 'num') ? -1 : 1;
      }} else {{
        if (colType === 'num') {{
          curDir = (curDir === -1) ? 1 : (curDir === 1 ? 0 : -1);
        }} else {{
          curDir = (curDir === 1) ? -1 : (curDir === -1 ? 0 : 1);
        }}
      }}

      headers.forEach(h => {{
        h.classList.remove('sorted-asc', 'sorted-desc');
        const ind = h.querySelector('.sort-ind');
        if (ind) ind.textContent = '⇅';
      }});

      const rows = Array.from(tbody.querySelectorAll('tr'));
      if (curDir === 0) {{
        rows.sort((a, b) => parseInt(a.dataset.origIdx, 10) - parseInt(b.dataset.origIdx, 10));
      }} else {{
        th.classList.add(curDir === 1 ? 'sorted-asc' : 'sorted-desc');
        const ind = th.querySelector('.sort-ind');
        if (ind) ind.textContent = (curDir === 1) ? '▲' : '▼';

        rows.sort((a, b) => {{
          const rawA = a.children[colIdx].getAttribute('data-sort') || '';
          const rawB = b.children[colIdx].getAttribute('data-sort') || '';
          if (colType === 'num') {{
            const nA = parseFloat(rawA) || 0;
            const nB = parseFloat(rawB) || 0;
            return (nA - nB) * curDir;
          }}
          return rawA.localeCompare(rawB, 'pt-BR', {{ sensitivity: 'base' }}) * curDir;
        }});
      }}
      rows.forEach(r => tbody.appendChild(r));
    }});
  }});

  function ajustarAlturaIframe() {{
    try {{
      const wrap = document.getElementById('wrap');
      if (window.frameElement && wrap) {{
        window.frameElement.style.height = (wrap.offsetHeight + 6) + 'px';
      }}
    }} catch (e) {{}}
  }}
  window.addEventListener('load', ajustarAlturaIframe);
  window.addEventListener('resize', ajustarAlturaIframe);
  setTimeout(ajustarAlturaIframe, 60);
}})();
</script>
</body>
</html>"""
    return html_completo, altura_iframe


# --- SIDEBAR: UPLOAD ---
with st.sidebar:
    st.header("1. Importação de Dados")

    xml_files = st.file_uploader(
        "XMLs dos Planos (Upload Manual)",
        type=["xml"],
        accept_multiple_files=True,
        key=f"xml_uploader_{st.session_state.xml_uploader_key}",
    )

    if xml_files or st.session_state.rede_xml_paths:
        if st.button("🗑️ Limpar todos os XMLs", use_container_width=True):
            st.session_state.xml_uploader_key += 1
            st.session_state.rede_xml_paths = []
            st.session_state.rede_erp_path = None
            st.session_state.rede_msg = ""
            st.rerun()

    st.markdown("**Ou carregar da Rede (P:) por data:**")
    col_dt, col_btn = st.columns([2, 1])
    with col_dt:
        data_input = st.text_input(
            "Data (DD/MM/AAAA)",
            placeholder="03/12/2026",
            label_visibility="collapsed",
        )
    with col_btn:
        btn_ir = st.button("Ir", use_container_width=True)

    if btn_ir and data_input:
        xmls_rede, erp_rede, msg_rede = buscar_arquivos_por_data(data_input)
        st.session_state.rede_xml_paths = xmls_rede
        st.session_state.rede_erp_path = erp_rede
        st.session_state.rede_msg = msg_rede

    if st.session_state.rede_msg:
        if st.session_state.rede_xml_paths:
            st.success(st.session_state.rede_msg)
        else:
            st.warning(st.session_state.rede_msg)

    st.divider()

    erp_pos_file = st.file_uploader(
        "Posição da Cota - ERP (.xlsx ou .pdf)",
        type=["xlsx", "pdf"],
        help="Aceita o Excel analítico ou o PDF 'Patrimônio Cota por Plano-Perfil-Submassa'.",
    )

xml_fonte = xml_files if xml_files else st.session_state.rede_xml_paths
if not xml_fonte:
    st.info("Faça o upload dos arquivos XML ou digite uma data na barra lateral e clique em **Ir**.")
    st.stop()

# 1. Processa XMLs (com cache)
if xml_files:
    itens_xml = tuple(("bytes", f.name, f.getvalue()) for f in xml_files)
else:
    itens_xml = tuple(("path", p, os.path.getmtime(p)) for p in st.session_state.rede_xml_paths)

df_pos_raw, df_headers = carregar_xmls_cached(itens_xml)

if df_pos_raw.empty:
    st.warning("Os arquivos XML encontrados não possuem estrutura `<carteira>` (planos).")
    st.stop()

# 2. Processa ERP (com cache)
df_erp_contas = pd.DataFrame()
data_erp_str = "Não carregado"
cods_xml_ativos = set(df_headers["codcart"].astype(str).str.zfill(6))

if erp_pos_file is not None:
    item_erp = ("bytes", erp_pos_file.name, erp_pos_file.getvalue())
    df_erp_contas, df_emp, data_erp_str = carregar_erp_cached(item_erp)
    if not df_emp.empty:
        df_emp = df_emp[df_emp["codcart"].astype(str).str.zfill(6).isin(cods_xml_ativos)]
        df_pos_raw = pd.concat([df_pos_raw, df_emp], ignore_index=True)
elif st.session_state.rede_erp_path is not None:
    p_erp = st.session_state.rede_erp_path
    item_erp = ("path", p_erp, os.path.getmtime(p_erp))
    df_erp_contas, df_emp, data_erp_str = carregar_erp_cached(item_erp)
    if not df_emp.empty:
        df_emp = df_emp[df_emp["codcart"].astype(str).str.zfill(6).isin(cods_xml_ativos)]
        df_pos_raw = pd.concat([df_pos_raw, df_emp], ignore_index=True)

# 3. Classifica todos os ativos pelo cadastro interno
df_pos = classificar_posicoes(df_pos_raw)

sem_cadastro = df_pos[df_pos["Segmento"].isna()]["isin"].unique()
if len(sem_cadastro) > 0:
    st.warning(f"⚠️ {len(sem_cadastro)} ISIN(s) sem cadastro em `cadastro_ativos.py`: {', '.join(sem_cadastro)}")

# --- SIDEBAR: FILTROS ---
with st.sidebar:
    st.header("2. Filtros")

    # 2.1 Modalidade (CD, CV, BD, PGA)
    mods_presentes = [m for m in MODALIDADES_ORDEM if m in df_pos["Modalidade"].unique()]
    if "Outros" in df_pos["Modalidade"].unique():
        mods_presentes.append("Outros")

    mods_sel = st.multiselect(
        "Modalidade",
        options=mods_presentes,
        default=mods_presentes,
    )
    df_mod = df_pos[df_pos["Modalidade"].isin(mods_sel)] if mods_sel else df_pos

    # 2.2 Planos (seleção múltipla; vazio = todos os planos da modalidade)
    planos_disp = sorted(df_mod["plano_xml"].dropna().unique().tolist())
    planos_sel = st.multiselect(
        "Planos",
        options=planos_disp,
        default=[],
        placeholder="Todos os planos (Consolidado)",
    )
    df_plano = df_mod[df_mod["plano_xml"].isin(planos_sel)] if planos_sel else df_mod

    # 2.3 Segmento
    segs_disp = sorted(df_plano["Segmento"].dropna().unique().tolist())
    segs_sel = st.multiselect("Segmento", segs_disp, default=segs_disp)
    df_filt = df_plano[df_plano["Segmento"].isin(segs_sel)]

    # 2.4 Estratégia
    ests_disp = sorted(df_filt["Estratégia"].dropna().unique().tolist())
    ests_sel = st.multiselect("Estratégia", ests_disp, default=ests_disp)
    df_filt = df_filt[df_filt["Estratégia"].isin(ests_sel)]

    # 2.5 Ativo (Fundo ou NTN-B)
    ativos_disp = sorted(df_filt["Ativo_Filtro"].dropna().unique().tolist())
    ativos_sel = st.multiselect(
        "Ativo (Fundo / NTN-B)",
        options=ativos_disp,
        default=[],
        placeholder="Todos os ativos",
    )
    if ativos_sel:
        df_filt = df_filt[df_filt["Ativo_Filtro"].isin(ativos_sel)]

# Rótulo amigável para o recorte atual de Planos/Modalidade
planos_ativos = sorted(df_plano["plano_xml"].dropna().unique().tolist())
if len(planos_ativos) == 1:
    titulo_recorte = planos_ativos[0]
elif len(planos_sel) > 1:
    titulo_recorte = f"{len(planos_sel)} Planos Selecionados"
elif len(mods_sel) < len(mods_presentes) and mods_sel:
    titulo_recorte = f"Modalidade: {', '.join(mods_sel)} ({len(planos_ativos)} planos)"
else:
    titulo_recorte = f"PREVISC (Consolidado — {len(planos_ativos)} planos)"

# --- ABAS DO SISTEMA ---
tab_pos, tab_rent, tab_cotas, tab_risco, tab_radar, tab_matriz = st.tabs([
    "📊 Posição & Alocação",
    "📈 Rentabilidade & Mercado",
    "🏦 Série Histórica de Cotas",
    "⚖️ Políticas & Risco",
    "🚦 Radar de Enquadramento",
    "📋 Alocação Plano x Ativo",
])

# ==============================================================================
# ABA 1: POSIÇÃO & ALOCAÇÃO
# ==============================================================================
with tab_pos:
    total_fin = df_filt["financeiro"].sum()
    data_xml_ref = df_headers["dtposicao"].max()
    data_xml_str = data_xml_ref.strftime("%d/%m/%Y") if pd.notna(data_xml_ref) else "-"

    df_tp = df_filt[df_filt["tipo_xml"] == "Título Público"]
    cupom_medio = (
        (df_tp["financeiro"] * df_tp["cupom"]).sum() / df_tp["financeiro"].sum()
        if df_tp["financeiro"].sum() > 0
        else 0.0
    )

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Posição XML", data_xml_str)
    c2.metric("Posição ERP (Empréstimos)", data_erp_str)
    c3.metric("Total Investimentos", f"R$ {total_fin:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    c4.metric("Planos no Filtro", len(planos_ativos))
    c5.metric("Cupom Médio NTN-B", f"IPCA + {cupom_medio:.2f}%")

    st.divider()

    g1, g2 = st.columns(2)
    with g1:
        st.subheader("Alocação por Segmento")
        df_seg = df_filt.groupby("Segmento", as_index=False)["financeiro"].sum()
        fig_seg = px.pie(
            df_seg,
            names="Segmento",
            values="financeiro",
            color="Segmento",
            color_discrete_map=CORES_SEGMENTO,
            hole=0.45,
        )
        fig_seg.update_traces(textinfo="percent+label")
        st.plotly_chart(fig_seg, use_container_width=True)

    with g2:
        st.subheader("Alocação por Estratégia (R$ Milhões)")
        df_est = df_filt.groupby("Estratégia", as_index=False)["financeiro"].sum().sort_values("financeiro", ascending=True)
        df_est["Milhões"] = df_est["financeiro"] / 1e6
        fig_est = px.bar(df_est, x="Milhões", y="Estratégia", orientation="h", text_auto=".1f")
        st.plotly_chart(fig_est, use_container_width=True)

    st.divider()

    # --- DETALHAMENTO POR ATIVO (TODOS OS ATIVOS) ---
    st.subheader("Detalhamento por Ativo")
    col_chk, col_tipo = st.columns([2, 2])
    with col_chk:
        agrupar_ntnb = st.checkbox("Agrupar todas as NTN-Bs em uma única linha (RF - ALM)", value=True)
    with col_tipo:
        tipo_grafico = st.radio(
            "Tipo de visualização",
            ["Treemap (Área)", "Pizza", "Barras"],
            horizontal=True,
            label_visibility="collapsed",
        )

    df_tab_base = df_filt.copy()
    if agrupar_ntnb:
        mask_ntnb = df_tab_base["tipo_xml"] == "Título Público"
        df_tab_base.loc[mask_ntnb, "isin"] = "RF - ALM"
        df_tab_base.loc[mask_ntnb, "Nome do Ativo"] = "RF - ALM (NTN-B)"

    df_tab = (
        df_tab_base.groupby(["isin", "Nome do Ativo", "Gestora", "Segmento", "Estratégia"], as_index=False)["financeiro"]
        .sum()
        .sort_values("financeiro", ascending=False)
    )
    df_tab["% Total"] = (df_tab["financeiro"] / total_fin * 100) if total_fin > 0 else 0.0
    df_tab["R$ Milhões"] = df_tab["financeiro"] / 1e6

    if not df_tab.empty:
        if tipo_grafico == "Treemap (Área)":
            fig_ativo = px.treemap(
                df_tab,
                path=["Segmento", "Nome do Ativo"],
                values="financeiro",
                color="Segmento",
                color_discrete_map=CORES_SEGMENTO,
                title=f"Alocação por Ativo — {titulo_recorte}",
            )
            fig_ativo.update_traces(
                texttemplate="<b>%{label}</b><br>R$ %{value:,.0f}<br>%{percentRoot:.1%}",
                hovertemplate="<b>%{label}</b><br>Valor: R$ %{value:,.2f}<br>% Total: %{percentRoot:.2%}<extra></extra>",
            )
            fig_ativo.update_layout(height=550, margin=dict(t=40, l=10, r=10, b=10))

        elif tipo_grafico == "Pizza":
            fig_ativo = px.pie(
                df_tab,
                names="Nome do Ativo",
                values="financeiro",
                hole=0.4,
                title=f"Alocação por Ativo — {titulo_recorte}",
            )
            fig_ativo.update_traces(textposition="inside", textinfo="percent+label")
            fig_ativo.update_layout(height=520, showlegend=True)

        else:
            df_chart_ativo = df_tab.sort_values("financeiro", ascending=True).copy()
            df_chart_ativo["Rótulo"] = df_chart_ativo.apply(
                lambda r: f"R$ {r['R$ Milhões']:,.1f}M ({r['% Total']:.1f}%)", axis=1
            )
            fig_ativo = px.bar(
                df_chart_ativo,
                x="R$ Milhões",
                y="Nome do Ativo",
                color="Segmento",
                color_discrete_map=CORES_SEGMENTO,
                orientation="h",
                text="Rótulo",
                title=f"Alocação por Ativo (R$ Milhões) — {titulo_recorte}",
            )
            fig_ativo.update_traces(textposition="outside")
            fig_ativo.update_layout(
                height=max(420, len(df_chart_ativo) * 32),
                xaxis_title="R$ Milhões",
                yaxis_title="",
                legend_title="Segmento",
            )

        st.plotly_chart(fig_ativo, use_container_width=True)

    st.dataframe(
        df_tab.style.format({
            "financeiro": "R$ {:,.2f}",
            "R$ Milhões": "{:,.2f}",
            "% Total": "{:.2f}%",
        }),
        use_container_width=True,
        hide_index=True,
    )

    if not df_erp_contas.empty:
        with st.expander("📋 Outras Contas do ERP (Conciliação Contábil / Dívida / Contingências / Taxa Adm)"):
            todos_selecionados = (not planos_sel) and (len(mods_sel) == len(mods_presentes))
            if todos_selecionados:
                df_erp_view = df_erp_contas[df_erp_contas["perfil_erp"] == "CONSOLIDADO"]
            else:
                df_erp_view = df_erp_contas[df_erp_contas["plano_xml"].isin(planos_ativos)]

            df_erp_sint = (
                df_erp_view[df_erp_view["cod_conta"].str.endswith(".00.00")]
                .groupby(["cod_conta", "conta"], as_index=False)[["saldo_anterior", "movimento", "saldo_atual"]]
                .sum()
                .sort_values("cod_conta")
            )
            st.dataframe(
                df_erp_sint.style.format({
                    "saldo_anterior": "R$ {:,.2f}",
                    "movimento": "R$ {:,.2f}",
                    "saldo_atual": "R$ {:,.2f}",
                }),
                use_container_width=True,
                hide_index=True,
            )

# ==============================================================================
# ABA 2: RENTABILIDADE & MERCADO
# ==============================================================================
with tab_rent:
    st.info("Em construção: aqui entrará a leitura do `rentabilidade_cota` do ERP + comparativo com CDI, IPCA e Meta Atuarial.")

# ==============================================================================
# ABA 3: SÉRIE HISTÓRICA DE COTAS
# ==============================================================================
with tab_cotas:
    st.info("Em construção: aqui entrará o banco histórico (SQLite) com a evolução diária das cotas dos fundos e planos.")

# ==============================================================================
# ABA 4: POLÍTICAS 2027 & RISCO
# ==============================================================================
with tab_risco:
    st.subheader(f"Política de Investimentos 2027–2031 — {titulo_recorte}")

    pol = obter_politica_plano(df_plano)
    pl_plano = df_plano["financeiro"].sum()
    vol_atual, ret_atual, df_risco_est = calcular_risco_carteira(df_plano)

    aloc_seg = df_plano.groupby("Segmento")["financeiro"].sum().to_dict()
    linhas_enq = []
    qtd_alertas = 0

    for seg in SEGMENTOS_ORDEM:
        val_atual = aloc_seg.get(seg, 0.0)
        pct_atual = (val_atual / pl_plano) if pl_plano > 0 else 0.0
        mn, obj, mx, leg = pol["segs"][seg]
        desvio_pp = (pct_atual - obj) * 100
        excedente_rs = val_atual - (pl_plano * obj)

        if pct_atual < mn - 1e-6 or pct_atual > mx + 1e-6:
            status = "⚠️ Desenquadrado"
            qtd_alertas += 1
        elif abs(pct_atual - obj) > 0.05:
            status = "🟡 Atenção (>5 p.p. do Obj)"
        else:
            status = "✅ Enquadrado"

        linhas_enq.append({
            "Segmento": seg,
            "Atual (R$)": val_atual,
            "Atual (%)": pct_atual * 100,
            "Mínimo PI (%)": mn * 100,
            "Objetivo PI 2027 (%)": obj * 100,
            "Máximo PI (%)": mx * 100,
            "Limite Legal 4.994 (%)": leg * 100,
            "Desvio vs Obj (p.p.)": desvio_pp,
            "Excedente / Necessidade (R$)": excedente_rs,
            "Status": status,
        })

    df_enq = pd.DataFrame(linhas_enq)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Referência / Meta 2027", f"{pol['meta']*100:.2f}% a.a.", pol["meta_desc"])
    k2.metric(
        "Retorno Esperado (Atual vs PI)",
        f"{ret_atual*100:.2f}% a.a.",
        f"{(ret_atual - pol['ret_esp'])*100:+.2f} p.p. vs PI ({pol['ret_esp']*100:.2f}%)",
    )
    k3.metric(
        "Volatilidade (Atual vs PI 2027)",
        f"{vol_atual*100:.2f}%",
        f"{(vol_atual - pol['vol_esp'])*100:+.2f} p.p. vs PI ({pol['vol_esp']*100:.2f}%)",
        delta_color="inverse",
    )
    k4.metric(
        "Enquadramento CMN 4.994 / PI",
        "OK" if qtd_alertas == 0 else f"{qtd_alertas} Alerta(s)",
        "Todos os segmentos nos limites" if qtd_alertas == 0 else "Verificar tabela abaixo",
        delta_color="normal" if qtd_alertas == 0 else "inverse",
    )

    st.divider()

    fig_pi = go.Figure()
    fig_pi.add_trace(go.Bar(
        name="Posição Atual (%)",
        x=df_enq["Segmento"],
        y=df_enq["Atual (%)"],
        text=df_enq["Atual (%)"].map(lambda v: f"{v:.1f}%"),
        textposition="outside",
    ))
    fig_pi.add_trace(go.Bar(
        name="Objetivo PI 2027 (%)",
        x=df_enq["Segmento"],
        y=df_enq["Objetivo PI 2027 (%)"],
        text=df_enq["Objetivo PI 2027 (%)"].map(lambda v: f"{v:.1f}%"),
        textposition="outside",
    ))
    fig_pi.update_layout(
        barmode="group",
        title="Alocação Atual vs. Alocação Objetivo (PI 2027–2031)",
        yaxis_title="% do Patrimônio",
        xaxis_title="",
        height=420,
    )
    st.plotly_chart(fig_pi, use_container_width=True)

    # 1. Tabela por Segmento
    st.subheader("Tabela de Enquadramento e Excedente Financeiro (por Segmento)")
    st.dataframe(
        df_enq.style.format({
            "Atual (R$)": "R$ {:,.2f}",
            "Atual (%)": "{:.2f}%",
            "Mínimo PI (%)": "{:.1f}%",
            "Objetivo PI 2027 (%)": "{:.2f}%",
            "Máximo PI (%)": "{:.1f}%",
            "Limite Legal 4.994 (%)": "{:.1f}%",
            "Desvio vs Obj (p.p.)": "{:+.2f}",
            "Excedente / Necessidade (R$)": "R$ {:+,.2f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    # 2. Tabela por Ativo (mesmas informações + Mandato PI)
    st.subheader("Tabela de Enquadramento e Excedente Financeiro (por Ativo)")
    df_enq_ativos, qtd_pi_ativos, qtd_planos_filtro = montar_enquadramento_ativos(df_plano)

    if qtd_pi_ativos == 0:
        st.caption("ℹ️ Os limites detalhados por ativo/mandato deste(s) plano(s) não foram encontrados.")
    elif qtd_pi_ativos < qtd_planos_filtro:
        st.caption(
            f"ℹ️ Limites por ativo ponderados sobre {qtd_pi_ativos} de {qtd_planos_filtro} planos do filtro."
        )

    ocultar_zerados_pi = st.checkbox(
        "Ocultar ativos sem posição atual e sem objetivo na PI (0%)",
        value=True,
    )
    if ocultar_zerados_pi and not df_enq_ativos.empty:
        mask_ativo_relevante = (
            (df_enq_ativos["Atual (R$)"].abs() > 0.01)
            | (df_enq_ativos["Objetivo PI 2027 (%)"].fillna(0) > 0)
        )
        df_enq_ativos_view = df_enq_ativos[mask_ativo_relevante].copy()
    else:
        df_enq_ativos_view = df_enq_ativos.copy()

    st.dataframe(
        df_enq_ativos_view.style.format(
            {
                "Atual (R$)": "R$ {:,.2f}",
                "Atual (%)": "{:.2f}%",
                "Mínimo PI (%)": "{:.2f}%",
                "Objetivo PI 2027 (%)": "{:.2f}%",
                "Máximo PI (%)": "{:.2f}%",
                "Limite Legal 4.994 (%)": "{:.1f}%",
                "Desvio vs Obj (p.p.)": "{:+.2f}",
                "Excedente / Necessidade (R$)": "R$ {:+,.2f}",
            },
            na_rep="-",
        ),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("📐 Detalhamento de Volatilidade e Retorno Esperado por Estratégia (Aditus)"):
        if not df_risco_est.empty:
            st.dataframe(
                df_risco_est.style.format({
                    "financeiro": "R$ {:,.2f}",
                    "Peso": "{:.2%}",
                    "Vol. Individual": "{:.2%}",
                    "Retorno Esperado": "{:.2%}",
                }),
                use_container_width=True,
                hide_index=True,
            )

# ==============================================================================
# ABA 5: RADAR DE ENQUADRAMENTO (RESPEITA MODALIDADE E PLANOS SELECIONADOS)
# ==============================================================================
with tab_radar:
    st.subheader(f"🚦 Radar Geral de Enquadramento — {titulo_recorte}")

    linhas_radar = []
    for p in planos_ativos:
        df_p = df_plano[df_plano["plano_xml"] == p]
        pl_p = df_p["financeiro"].sum()
        mod_p = df_p["Modalidade"].iloc[0] if not df_p.empty else "-"
        pol_p = obter_politica_plano(df_p)
        vol_p, ret_p, _ = calcular_risco_carteira(df_p)

        aloc_p = df_p.groupby("Segmento")["financeiro"].sum().to_dict()

        alertas_desenq = []
        alertas_atencao = []
        pcts_seg = {}

        for seg in SEGMENTOS_ORDEM:
            val_s = aloc_p.get(seg, 0.0)
            pct_s = (val_s / pl_p) if pl_p > 0 else 0.0
            mn, obj, mx, _ = pol_p["segs"][seg]
            pcts_seg[seg] = pct_s * 100

            if pct_s < mn - 1e-6:
                alertas_desenq.append(f"{seg} abaixo do Mín ({pct_s*100:.1f}% < {mn*100:.0f}%)")
            elif pct_s > mx + 1e-6:
                alertas_desenq.append(f"{seg} acima do Máx ({pct_s*100:.1f}% > {mx*100:.0f}%)")
            elif abs(pct_s - obj) > 0.05:
                sinal = "+" if (pct_s - obj) > 0 else ""
                alertas_atencao.append(f"{seg} ({sinal}{(pct_s - obj)*100:.1f} p.p. do Obj)")

        vol_acima = (vol_p - pol_p["vol_esp"]) > 0.0005
        if vol_acima:
            alertas_atencao.append(f"Vol. acima da PI ({vol_p*100:.2f}% > {pol_p['vol_esp']*100:.2f}%)")

        if alertas_desenq:
            status_geral = "🔴 Desenquadrado"
            prioridade = 1
            detalhe = " | ".join(alertas_desenq + alertas_atencao)
        elif alertas_atencao:
            status_geral = "🟡 Atenção"
            prioridade = 2
            detalhe = " | ".join(alertas_atencao)
        else:
            status_geral = "🟢 Enquadrado"
            prioridade = 3
            detalhe = "Dentro dos limites e próximo ao objetivo"

        linhas_radar.append({
            "_prioridade": prioridade,
            "Status": status_geral,
            "Modalidade": mod_p,
            "Plano": p,
            "PL (R$ Mi)": pl_p / 1e6,
            "Renda Fixa (%)": pcts_seg.get("Renda Fixa", 0.0),
            "Renda Variável (%)": pcts_seg.get("Renda Variável", 0.0),
            "Estruturados (%)": pcts_seg.get("Estruturados", 0.0),
            "Exterior (%)": pcts_seg.get("Exterior", 0.0),
            "Op. Participantes (%)": pcts_seg.get("Op. Participantes", 0.0),
            "Vol. Atual (%)": vol_p * 100,
            "Vol. PI (%)": pol_p["vol_esp"] * 100,
            "Desvio Vol. (p.p.)": (vol_p - pol_p["vol_esp"]) * 100,
            "Alertas / Motivos": detalhe,
        })

    df_radar = pd.DataFrame(linhas_radar).sort_values(["_prioridade", "PL (R$ Mi)"], ascending=[True, False])

    qtd_total = len(df_radar)
    qtd_desenq = (df_radar["Status"] == "🔴 Desenquadrado").sum()
    qtd_atencao = (df_radar["Status"] == "🟡 Atenção").sum()
    qtd_ok = (df_radar["Status"] == "🟢 Enquadrado").sum()

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Planos Analisados", qtd_total)
    r2.metric("🔴 Desenquadrados (Mín/Máx)", int(qtd_desenq))
    r3.metric("🟡 Em Atenção (>5 p.p. ou Vol.)", int(qtd_atencao))
    r4.metric("🟢 Enquadrados", int(qtd_ok))

    st.divider()

    filtro_status = st.radio(
        "Exibir:",
        ["Todos os Planos", "Apenas Alertas (Desenquadrados + Atenção)", "Apenas Desenquadrados"],
        horizontal=True,
    )

    df_radar_view = df_radar.copy()
    if filtro_status == "Apenas Alertas (Desenquadrados + Atenção)":
        df_radar_view = df_radar_view[df_radar_view["_prioridade"] <= 2]
    elif filtro_status == "Apenas Desenquadrados":
        df_radar_view = df_radar_view[df_radar_view["_prioridade"] == 1]

    cols_exibir = [c for c in df_radar_view.columns if c != "_prioridade"]

    def _colorir_status(row):
        if row["Status"] == "🔴 Desenquadrado":
            return ["background-color: #FDECEC"] * len(row)
        elif row["Status"] == "🟡 Atenção":
            return ["background-color: #FFF9E6"] * len(row)
        return [""] * len(row)

    st.dataframe(
        df_radar_view[cols_exibir]
        .style.apply(_colorir_status, axis=1)
        .format({
            "PL (R$ Mi)": "R$ {:,.2f}",
            "Renda Fixa (%)": "{:.1f}%",
            "Renda Variável (%)": "{:.1f}%",
            "Estruturados (%)": "{:.1f}%",
            "Exterior (%)": "{:.1f}%",
            "Op. Participantes (%)": "{:.1f}%",
            "Vol. Atual (%)": "{:.2f}%",
            "Vol. PI (%)": "{:.2f}%",
            "Desvio Vol. (p.p.)": "{:+.2f}",
        }),
        use_container_width=True,
        hide_index=True,
        height=560,
    )

    st.divider()
    df_vol_chart = df_radar.sort_values("Desvio Vol. (p.p.)", ascending=False)
    fig_vol_all = go.Figure()
    fig_vol_all.add_trace(go.Bar(
        name="Volatilidade Atual (%)",
        x=df_vol_chart["Plano"],
        y=df_vol_chart["Vol. Atual (%)"],
        marker_color="#475E60",
    ))
    fig_vol_all.add_trace(go.Bar(
        name="Volatilidade PI 2027 (%)",
        x=df_vol_chart["Plano"],
        y=df_vol_chart["Vol. PI (%)"],
        marker_color="#61ADA8",
    ))
    fig_vol_all.update_layout(
        barmode="group",
        title="Comparativo de Risco: Volatilidade Atual vs. PI 2027",
        yaxis_title="Volatilidade (% a.a.)",
        xaxis_tickangle=-45,
        height=460,
    )
    st.plotly_chart(fig_vol_all, use_container_width=True)

# ==============================================================================
# ABA 6: ALOCAÇÃO PLANO X ATIVO (RODAPÉ DE PATRIMÔNIO TOTAL SEMPRE FIXO)
# ==============================================================================
with tab_matriz:
    st.subheader(f"📋 Alocação por Plano e Ativo — {titulo_recorte}")

    pl_total_recorte = float(df_plano["financeiro"].sum())
    qtd_ativos_recorte = int(df_filt["Ativo_Filtro"].nunique())

    m1, m2, m3 = st.columns(3)
    m1.metric("Planos Exibidos", len(planos_ativos))
    m2.metric("Ativos no Filtro", qtd_ativos_recorte)
    m3.metric(
        "Patrimônio Total dos Planos",
        f"R$ {pl_total_recorte:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
    )

    st.divider()

    MAPA_DISPOSICAO = {
        "Ativos nas Linhas × Planos nas Colunas": "ativos_linhas",
        "Planos na 1ª Coluna × Ativos nas Colunas": "planos_linhas",
        "Lista por Plano (1ª Coluna = Plano)": "lista_plano",
    }
    MAPA_CELULA = {
        "R$ e % (Colunas lado a lado)": "separado",
        "Compacto: R$ (%) juntos": "compacto",
        "Apenas Valores (R$)": "apenas_rs",
        "Apenas Percentual (%)": "apenas_pct",
    }

    disp_label = st.radio(
        "Disposição da Tabela:",
        list(MAPA_DISPOSICAO.keys()),
        horizontal=True,
    )
    disp_cod = MAPA_DISPOSICAO[disp_label]

    col_op1, col_op2, col_op3 = st.columns([2.4, 1.3, 1.3])
    with col_op1:
        if disp_cod != "lista_plano":
            cel_label = st.radio(
                "Exibição dos Valores:",
                list(MAPA_CELULA.keys()),
                horizontal=True,
            )
            cel_cod = MAPA_CELULA[cel_label]
        else:
            cel_cod = "separado"
            st.caption("Clique em qualquer cabeçalho para ordenar; a linha de Patrimônio Total permanece fixa no final.")
    with col_op2:
        agrupar_ntnb_m = st.checkbox(
            "Agrupar NTN-Bs (RF - ALM)",
            value=True,
            key="chk_ntnb_matriz",
        )
    with col_op3:
        ocultar_zeros_m = st.checkbox(
            "Ocultar ativos zerados",
            value=True,
            key="chk_zeros_matriz",
        )

    spec_mat, df_mat_excel = montar_dados_plano_ativo(
        df_filt=df_filt,
        df_plano=df_plano,
        disposicao=disp_cod,
        modo_celula=cel_cod,
        agrupar_ntnb=agrupar_ntnb_m,
        ocultar_zerados=ocultar_zeros_m,
    )

    if not spec_mat:
        st.warning("Nenhum dado encontrado para os filtros selecionados.")
    else:
        html_mat, altura_mat = gerar_html_tabela_rodape_fixo(spec_mat, max_height_px=650)
        components.html(html_mat, height=altura_mat, scrolling=False)

        buf_xlsx = io.BytesIO()
        with pd.ExcelWriter(buf_xlsx, engine="openpyxl") as writer:
            df_mat_excel.to_excel(
                writer,
                sheet_name="Alocacao_Plano_Ativo",
                index=(disp_cod != "lista_plano"),
            )

        st.download_button(
            label="📥 Baixar Tabela em Excel (.xlsx)",
            data=buf_xlsx.getvalue(),
            file_name="alocacao_plano_por_ativo_previsc.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )