import io
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from parser_xml import parse_anbima_xmls
from parser_erp import parse_erp_posicao
from cadastro_ativos import classificar_posicoes, MODALIDADES_ORDEM
from politicas_2027 import SEGMENTOS_ORDEM, obter_politica_plano, calcular_risco_carteira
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

if erp_pos_file is not None:
    item_erp = ("bytes", erp_pos_file.name, erp_pos_file.getvalue())
    df_erp_contas, df_emp, data_erp_str = carregar_erp_cached(item_erp)
    if not df_emp.empty:
        df_pos_raw = pd.concat([df_pos_raw, df_emp], ignore_index=True)
elif st.session_state.rede_erp_path is not None:
    p_erp = st.session_state.rede_erp_path
    item_erp = ("path", p_erp, os.path.getmtime(p_erp))
    df_erp_contas, df_emp, data_erp_str = carregar_erp_cached(item_erp)
    if not df_emp.empty:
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
tab_pos, tab_rent, tab_cotas, tab_risco, tab_radar = st.tabs([
    "📊 Posição & Alocação",
    "📈 Rentabilidade & Mercado",
    "🏦 Série Histórica de Cotas",
    "⚖️ Políticas & Risco",
    "🚦 Radar de Enquadramento",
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

    st.subheader("Tabela de Enquadramento e Excedente Financeiro")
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

    with st.expander("📐 Detalhamento de Volatilidade e Retorno Esperado por Estratégia (Aditus 2027)"):
        if not df_risco_est.empty:
            st.dataframe(
                df_risco_est.style.format({
                    "financeiro": "R$ {:,.2f}",
                    "Peso": "{:.2%}",
                    "Vol. Individual": "{:.2%}",
                    "Retorno 2027": "{:.2%}",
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