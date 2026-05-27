import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from engine import (
    get_phreeqc, METAL_REGISTRY, obter_minerais, obter_cores,
    nome_limpo, motor_titulacao_universal, rodar_circuito_cascata,
    calcular_balanco_massa, DB_PHREEQC, DB_LLNL, DB_LABELS,
)
from export import exportar_csv, exportar_excel, exportar_grafico
from locales import STRINGS
from sensitivity import rodar_analise_sensibilidade, otimizar_naoh
from economics import calcular_custo_operacional

# ==========================================
# PAGE CONFIG
# ==========================================
st.set_page_config(
    page_title="Hydromet Simulator",
    page_icon="⚗️",
    layout="wide",
)

# ==========================================
# CUSTOM CSS — Professional styling
# ==========================================
st.markdown("""
<style>
    /* ── Import professional font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* ── Global overrides ── */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* ── Header banner ── */
    .header-banner {
        background: linear-gradient(135deg, #1A365D 0%, #2B6CB0 50%, #2C5282 100%);
        border-radius: 8px;
        padding: 2rem 2.5rem;
        margin-bottom: 1.5rem;
        color: white;
        position: relative;
        overflow: hidden;
    }
    .header-banner::before {
        content: '';
        position: absolute;
        top: 0; right: 0; bottom: 0; left: 0;
        background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.03'%3E%3Ccircle cx='30' cy='30' r='2'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
        pointer-events: none;
    }
    .header-title {
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin: 0 0 0.25rem 0;
        color: #FFFFFF;
    }
    .header-version {
        display: inline-block;
        background: rgba(255,255,255,0.15);
        border: 1px solid rgba(255,255,255,0.25);
        border-radius: 4px;
        padding: 0.15rem 0.5rem;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        color: #E2E8F0;
        margin-left: 0.75rem;
        vertical-align: middle;
    }
    .header-subtitle {
        font-size: 0.95rem;
        color: #CBD5E0;
        line-height: 1.6;
        margin-top: 0.5rem;
        max-width: 900px;
    }
    .header-badges {
        margin-top: 0.75rem;
        display: flex;
        gap: 1.5rem;
        flex-wrap: wrap;
    }
    .header-badge {
        display: flex;
        align-items: center;
        gap: 0.35rem;
        font-size: 0.78rem;
        color: #A0C4E8;
        font-weight: 500;
    }
    .header-badge-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #68D391;
        display: inline-block;
    }

    /* ── Methodology section styling ── */
    .methodology-box {
        background: #F7FAFC;
        border-left: 3px solid #2B6CB0;
        border-radius: 0 6px 6px 0;
        padding: 1rem 1.25rem;
        font-size: 0.88rem;
        line-height: 1.7;
        color: #2D3748;
        margin-bottom: 1rem;
    }
    .methodology-box strong {
        color: #1A365D;
    }

    /* ── Section headers ── */
    .section-divider {
        border: none;
        border-top: 1px solid #E2E8F0;
        margin: 1.5rem 0;
    }

    /* ── Metric cards refinement ── */
    [data-testid="stMetric"] {
        background: #F7FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 0.75rem 1rem;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        color: #4A5568 !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.4rem !important;
        font-weight: 700 !important;
        color: #1A365D !important;
    }

    /* ── Download buttons ── */
    .stDownloadButton > button {
        background: #F7FAFC !important;
        border: 1px solid #CBD5E0 !important;
        color: #2D3748 !important;
        font-weight: 500 !important;
        font-size: 0.85rem !important;
    }
    .stDownloadButton > button:hover {
        background: #EDF2F7 !important;
        border-color: #2B6CB0 !important;
        color: #2B6CB0 !important;
    }

    /* ── Hide default Streamlit header/footer ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ==========================================
# LANGUAGE SELECTOR (top of sidebar)
# ==========================================
lang_code = st.sidebar.selectbox(
    "🌐 Language / Idioma",
    options=['en', 'pt'],
    format_func=lambda x: 'English' if x == 'en' else 'Português (BR)',
    key="lang",
)
t = STRINGS[lang_code]

st.sidebar.markdown("---")

# ==========================================
# COMPOSITION PRESETS
# ==========================================

# Cada preset: {chave_METAL_REGISTRY: mmol, ...} + '_pH': float + '_temp': float
COMPOSITION_PRESETS = {
    'amd': {
        '_pH': 2.0,
        '_temp': 25.0,
        'Fe(3)': 15.0,
        'Al':    8.0,
        'Mn(2)': 2.5,
        'Zn':    1.5,
        'S(6)':  80.0,
    },
    'laterite': {
        '_pH': 1.5,
        '_temp': 40.0,
        'Fe(3)': 5.0,
        'Al':    3.0,
        'Mn(2)': 4.0,
        'Mg':    12.0,
        'S(6)':  60.0,
    },
    'lithium': {
        '_pH': 7.0,
        '_temp': 25.0,
        'Mg':    30.0,
        'Ca':    10.0,
        'S(6)':  20.0,
    },
}

st.sidebar.subheader(t['preset_header'])
st.sidebar.caption(t['preset_caption'])

preset_options = [
    t['preset_none'],
    t['preset_amd'],
    t['preset_laterite'],
    t['preset_lithium'],
]
preset_keys = [None, 'amd', 'laterite', 'lithium']

preset_choice = st.sidebar.selectbox(
    t['preset_header'],
    options=range(len(preset_options)),
    format_func=lambda i: preset_options[i],
    key='preset_choice',
    label_visibility='collapsed',
)
preset_key = preset_keys[preset_choice]

# Descrição do preset selecionado
if preset_key == 'amd':
    st.sidebar.caption(f"📌 {t['preset_amd_desc']}")
elif preset_key == 'laterite':
    st.sidebar.caption(f"📌 {t['preset_laterite_desc']}")
elif preset_key == 'lithium':
    st.sidebar.caption(f"📌 {t['preset_lithium_desc']}")

st.sidebar.markdown("---")

db_choice = st.sidebar.radio(
    t['db_toggle_label'],
    options=[DB_PHREEQC, DB_LLNL],
    format_func=lambda x: DB_LABELS[x],
    index=0,
    key='db_choice',
    help=t['db_toggle_help'],
)

st.sidebar.markdown("---")

# ==========================================
# PHREEQC ENGINE (database-aware singleton)
# ==========================================
@st.cache_resource
def carregar_motor(database: str):
    return get_phreeqc(database)

pp = carregar_motor(db_choice)


# ==========================================
# SCIENTIFIC CHART STYLE
# ==========================================
def criar_grafico(df, titulo, metais_ativos):
    """Publication-quality dissolved concentration vs pH chart."""

    fig, ax = plt.subplots(figsize=(10, 4.5))

    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FAFBFC')

    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
    for spine in ['bottom', 'left']:
        ax.spines[spine].set_linewidth(0.6)
        ax.spines[spine].set_color('#CBD5E0')

    for chave in metais_ativos:
        info = METAL_REGISTRY[chave]
        coluna = f"{info['label_curto']}_Dissolvido"
        if coluna in df.columns:
            ax.plot(
                df['pH'], df[coluna],
                label=f"{info['label_curto']}",
                color=info['color'],
                linewidth=1.8,
                marker='o',
                markersize=2.2,
                markevery=max(1, len(df) // 20),
                zorder=3,
            )

    ax.set_title(titulo, fontsize=11, fontweight='600', pad=14, color='#1A202C',
                 fontfamily='Inter')
    ax.set_xlabel(t['axis_x'], fontsize=9.5, labelpad=8, color='#4A5568')
    ax.set_ylabel(t['axis_y'], fontsize=9.5, labelpad=8, color='#4A5568')

    ax.legend(
        fontsize=8.5,
        frameon=True,
        fancybox=False,
        edgecolor='#E2E8F0',
        loc='upper right',
        framealpha=0.95,
    )

    ax.grid(True, axis='y', linestyle='-', alpha=0.2, linewidth=0.5, color='#A0AEC0')
    ax.grid(True, axis='x', linestyle=':', alpha=0.15, linewidth=0.4, color='#A0AEC0')
    ax.tick_params(axis='both', labelsize=8.5, colors='#4A5568', length=3, width=0.5)
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.2f'))

    fig.tight_layout()
    return fig


def _mostrar_sensitivity(df_sens: 'pd.DataFrame', alvo: str, t: dict):
    """Renders the sensitivity analysis tornado chart and downloadable results table."""
    import matplotlib.patches as mpatches

    col_delta = f'ΔRec_{alvo} (pp)'
    # Fallback: use first available ΔRec column
    delta_cols = [c for c in df_sens.columns if c.startswith('ΔRec_')]
    if col_delta not in df_sens.columns and delta_cols:
        col_delta = delta_cols[0]

    if col_delta not in df_sens.columns:
        st.warning("No sensitivity data available.")
        return

    # Build tornado: max absolute impact per variable
    df_impact = (
        df_sens.groupby('Variável')[col_delta]
        .apply(lambda x: x.abs().max())
        .dropna()
        .sort_values(ascending=True)
    )

    fig_t, ax_t = plt.subplots(figsize=(9, max(3.5, len(df_impact) * 0.55)))
    fig_t.patch.set_facecolor('#FFFFFF')
    ax_t.set_facecolor('#FAFBFC')
    for spine in ['top', 'right']:
        ax_t.spines[spine].set_visible(False)

    color_pos = '#48BB78'
    color_neg = '#F56565'

    for i, var in enumerate(df_impact.index):
        sub = df_sens[df_sens['Variável'] == var]
        for _, row in sub.iterrows():
            val = row.get(col_delta, float('nan'))
            if pd.isna(val):
                continue
            color = color_pos if val >= 0 else color_neg
            ax_t.barh(i, val, height=0.5, color=color, alpha=0.85)

    ax_t.set_yticks(range(len(df_impact)))
    ax_t.set_yticklabels(list(df_impact.index), fontsize=9, color='#2D3748')
    ax_t.axvline(0, color='#4A5568', linewidth=0.9)
    ax_t.set_xlabel(t['sens_tornado_xlabel'], fontsize=9.5, color='#4A5568')
    ax_t.set_title(t['sens_tornado_title'].format(alvo=alvo),
                   fontsize=11, fontweight='600', color='#1A202C', pad=12)
    ax_t.grid(True, axis='x', alpha=0.18, linewidth=0.5)
    ax_t.tick_params(colors='#4A5568', labelsize=8.5)

    legend_elems = [
        mpatches.Patch(facecolor=color_pos, alpha=0.85, label='+10%/+20%'),
        mpatches.Patch(facecolor=color_neg, alpha=0.85, label='−10%/−20%'),
    ]
    ax_t.legend(handles=legend_elems, fontsize=8, loc='lower right')
    fig_t.tight_layout()
    st.pyplot(fig_t)
    plt.close(fig_t)

    # Download table
    csv_sens = df_sens.to_csv(index=False).encode('utf-8')
    st.download_button(t['sens_download'], data=csv_sens,
                       file_name='sensitivity_results.csv', mime='text/csv')


def _mostrar_otimizacao(opt: dict, constraint_rec: float, t: dict):
    """Renders the NaOH optimization curve and optimal point summary."""
    if opt['ph_otimo'] is None:
        st.warning("Optimization failed — no valid simulation points.")
        return

    alvo = opt['alvo']
    df_curva = opt['df_curva']
    col_rec = f'Recuperação {alvo} (%)'

    # Result message
    if opt['recuperacao_otima_pct'] >= constraint_rec:
        st.success(t['optim_result_ok'].format(
            ph=opt['ph_otimo'],
            naoh=opt['naoh_otimo_mmol'],
            alvo=alvo,
            rec=opt['recuperacao_otima_pct'],
        ))
    else:
        st.warning(t['optim_result_nok'].format(
            constraint=constraint_rec,
            ph=opt['ph_otimo'],
            rec=opt['recuperacao_otima_pct'],
        ))

    if df_curva.empty:
        return

    # Optimization curve
    fig_o, ax_o = plt.subplots(figsize=(8, 4))
    fig_o.patch.set_facecolor('#FFFFFF')
    ax_o.set_facecolor('#FAFBFC')
    for spine in ['top', 'right']:
        ax_o.spines[spine].set_visible(False)

    ax_o.plot(df_curva['NaOH (mmol)'], df_curva[col_rec],
              color='#2B6CB0', linewidth=1.8, marker='o', markersize=3.5, zorder=3)

    # Mark optimal point
    ax_o.scatter([opt['naoh_otimo_mmol']], [opt['recuperacao_otima_pct']],
                 color='#E53E3E', s=80, zorder=5, label=f"Optimal (pH {opt['ph_otimo']:.2f})")

    # Constraint line
    ax_o.axhline(constraint_rec, color='#ED8936', linewidth=1.0,
                 linestyle='--', label=f"Constraint: {constraint_rec}%")

    ax_o.set_xlabel(t['optim_xlabel'], fontsize=9.5, color='#4A5568')
    ax_o.set_ylabel(t['optim_ylabel'].format(alvo=alvo), fontsize=9.5, color='#4A5568')
    ax_o.set_title(t['optim_curve_title'].format(alvo=alvo),
                   fontsize=11, fontweight='600', color='#1A202C', pad=12)
    ax_o.legend(fontsize=8.5, framealpha=0.9, edgecolor='#E2E8F0')
    ax_o.grid(True, axis='y', alpha=0.2, linewidth=0.5)
    ax_o.tick_params(colors='#4A5568', labelsize=8.5)
    fig_o.tight_layout()
    st.pyplot(fig_o)
    plt.close(fig_o)



# ==========================================
# HEADER BANNER
# ==========================================
_db_badge_label = t.get('db_badge_llnl') if db_choice == DB_LLNL else t.get('db_badge_phreeqc')
_header_badges = {
    'en': {
        'engine': f'Engine: {_db_badge_label}',
        'species': '14 Configurable Species',
        'export': 'CSV / Excel / PNG Export',
    },
    'pt': {
        'engine': f'Motor: {_db_badge_label}',
        'species': '14 Espécies Configuráveis',
        'export': 'Exportação CSV / Excel / PNG',
    },
}
hb = _header_badges[lang_code]

st.markdown(f"""
<div class="header-banner">
    <div class="header-title">
        Hydromet Simulator
        <span class="header-version">v0.3</span>
    </div>
    <div class="header-subtitle">
        {t['app_subtitle'].replace('**', '').replace('*', '')}
    </div>
    <div class="header-badges">
        <span class="header-badge"><span class="header-badge-dot"></span>{hb['engine']}</span>
        <span class="header-badge"><span class="header-badge-dot"></span>{hb['species']}</span>
        <span class="header-badge"><span class="header-badge-dot"></span>{hb['export']}</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Methodology section
with st.expander(f"📖 {t['methodology_header']}"):
    st.markdown(f"""<div class="methodology-box">{t['methodology_text']}</div>""",
                unsafe_allow_html=True)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ==========================================
# SIDEBAR — INPUT PARAMETERS
# ==========================================
st.sidebar.header(t['sidebar_header'])

# Se um preset foi escolhido, usa seus valores como default para os widgets
_preset_data = COMPOSITION_PRESETS.get(preset_key, {})
ph_inicial = st.sidebar.slider(
    t['ph_label'], 0.0, 7.0,
    float(_preset_data.get('_pH', 2.0)),
    0.1,
)
temp = st.sidebar.number_input(
    t['temp_label'],
    value=float(_preset_data.get('_temp', 25.0)),
    min_value=0.0,
    max_value=100.0,
)

st.sidebar.markdown("---")
st.sidebar.subheader(t['species_header'])
st.sidebar.caption(t['species_caption'])

# Dynamic metal inputs from METAL_REGISTRY — base metals
metais_ativos = []
quimica_bruta = {}
label_key = f"label_{lang_code}"

for chave, info in METAL_REGISTRY.items():
    if info.get('grupo') != 'base':
        continue
    # Valor default: preset (se ativo) ou default do registro
    _preset_conc = _preset_data.get(chave)
    _default_ativo = (chave in _preset_data) if preset_key else info['ativo_padrao']
    ativo = st.sidebar.checkbox(
        info[label_key],
        value=_default_ativo,
        key=f"chk_{chave}",
    )
    if ativo:
        conc = st.sidebar.number_input(
            t['conc_label'].format(symbol=info['label_curto']),
            value=float(_preset_conc) if _preset_conc is not None else info['default_mmol'],
            min_value=0.1,
            step=0.5,
            key=f"conc_{chave}",
        )
        metais_ativos.append(chave)
        quimica_bruta[chave] = conc

# REE section — separated visually
st.sidebar.markdown("---")
st.sidebar.subheader(t['ree_header'])
st.sidebar.caption(t['ree_caption'])

for chave, info in METAL_REGISTRY.items():
    if info.get('grupo') != 'ree':
        continue
    ativo = st.sidebar.checkbox(
        info[label_key],
        value=info['ativo_padrao'],
        key=f"chk_{chave}",
    )
    if ativo:
        conc = st.sidebar.number_input(
            t['conc_label'].format(symbol=info['label_curto']),
            value=info['default_mmol'],
            min_value=0.01,
            step=0.1,
            key=f"conc_{chave}",
        )
        metais_ativos.append(chave)
        quimica_bruta[chave] = conc

st.sidebar.markdown("---")
st.sidebar.subheader(t['plant_header'])
usar_cascata = st.sidebar.checkbox(t['cascade_toggle'], value=False)

# Target options (cations only, exclude S(6))
metais_alvo_opcoes = [
    info['label_curto']
    for chave, info in METAL_REGISTRY.items()
    if chave in metais_ativos and chave != 'S(6)'
]

if usar_cascata:
    st.sidebar.caption(t['cascade_caption'])
    ordem_cascata = st.sidebar.multiselect(
        t['cascade_order_label'],
        options=metais_alvo_opcoes,
        default=metais_alvo_opcoes[:2] if len(metais_alvo_opcoes) >= 2 else metais_alvo_opcoes,
        key="ordem_cascata",
    )
else:
    alvo_simples = st.sidebar.selectbox(
        t['single_target_label'],
        options=metais_alvo_opcoes if metais_alvo_opcoes else ['—'],
        key="alvo_simples",
    )

# ==========================================
# SIDEBAR v0.4 — Economic Parameters & Analysis Toggles
# ==========================================
st.sidebar.markdown("---")
st.sidebar.subheader(t['econ_header'])
preco_naoh   = st.sidebar.number_input(t['econ_naoh_price'], value=0.50, min_value=0.01, step=0.05, format="%.2f", key='preco_naoh')
vazao_alim   = st.sidebar.number_input(t['econ_flow'],       value=10.0, min_value=0.1,  step=1.0,  format="%.1f", key='vazao_alim')
densidade    = st.sidebar.number_input(t['econ_density'],    value=1.05, min_value=0.5,  step=0.01, format="%.2f", key='densidade')

st.sidebar.markdown("---")
rodar_sens   = st.sidebar.checkbox(t['sens_toggle'],  value=False, key='rodar_sens')
if rodar_sens:
    st.sidebar.caption(t['sens_toggle_caption'])
rodar_optim  = st.sidebar.checkbox(t['optim_toggle'], value=False, key='rodar_optim')
if rodar_optim:
    st.sidebar.caption(t['optim_toggle_caption'])
    constraint_rec = st.sidebar.slider(t['optim_constraint'], 50, 99, 90, key='constraint_rec')
else:
    constraint_rec = 90

# ==========================================
# VALIDATION
# ==========================================
pode_simular = True
if len(metais_ativos) < 2:
    st.warning(t['warn_min_species'])
    pode_simular = False

if usar_cascata and (not metais_alvo_opcoes or len(ordem_cascata) < 1):
    st.warning(t['warn_min_stages'])
    pode_simular = False

# ==========================================
# RUN SIMULATION
# ==========================================
if st.button(f"▶  {t['run_button']}", type="primary", disabled=not pode_simular):
    with st.spinner(t['spinner_text']):

        fisico = {'pH': ph_inicial, 'temperature': temp}
        qual_reagente = 'NaOH'
        quais_minerais = obter_minerais(metais_ativos, database=db_choice)

        try:
            if usar_cascata:
                # ── CASCADE MODE ──────────────────────────
                resultados = rodar_circuito_cascata(
                    fisico, quimica_bruta, qual_reagente,
                    quais_minerais, ordem_cascata,
                    database=db_choice,
                )

                st.success(t['cascade_success'].format(n=len(resultados)))

                # Summary metrics
                cols_metricas = st.columns(len(resultados))
                for idx, (alvo, df) in enumerate(resultados):
                    with cols_metricas[idx]:
                        ph_final = df['pH'].iloc[-1]
                        reagente_total = df['Reagente_Adicionado_mmol'].iloc[-1]
                        st.metric(
                            label=t['stage_metric_label'].format(n=idx+1, target=alvo),
                            value=f"pH {ph_final:.2f}",
                            delta=f"{reagente_total:.1f} mmol NaOH",
                        )

                st.markdown("---")

                # Charts in tabs
                tabs = st.tabs([
                    t['stage_tab_label'].format(n=i+1, target=alvo)
                    for i, (alvo, _) in enumerate(resultados)
                ])
                figs = []
                for idx, (alvo, df) in enumerate(resultados):
                    with tabs[idx]:
                        if len(df) < 2:
                            st.warning(t['warn_saturated'].format(target=alvo))
                        fig = criar_grafico(
                            df,
                            t['chart_title_cascade'].format(n=idx+1, target=alvo),
                            metais_ativos,
                        )
                        st.pyplot(fig)
                        figs.append(fig)

                # Mass balance table
                st.markdown("---")
                st.subheader(t['mass_balance_header'])
                balanco_df = calcular_balanco_massa(quimica_bruta, resultados)

                # Rename columns to match locale
                col_map = {
                    'Estágio': t['col_stage'],
                    'Íon': t['col_ion'],
                    'Entrada (mmol)': t['col_input'],
                    'Saída (mmol)': t['col_output'],
                    'Precipitado (mmol)': t['col_precipitated'],
                    'Remoção (%)': t['col_removal'],
                }
                balanco_display = balanco_df.rename(columns=col_map)

                st.dataframe(
                    balanco_display.style.format({
                        t['col_input']: '{:.4f}',
                        t['col_output']: '{:.4f}',
                        t['col_precipitated']: '{:.4f}',
                        t['col_removal']: '{:.2f}%',
                    }),
                    use_container_width=True,
                    hide_index=True,
                )

                # Export buttons
                st.markdown("---")
                st.subheader(t['export_header'])
                col_exp1, col_exp2, col_exp3 = st.columns(3)

                with col_exp1:
                    csv_bytes = exportar_csv(resultados)
                    st.download_button(
                        f"📄 {t['btn_csv']}",
                        data=csv_bytes,
                        file_name="hydromet_results.csv",
                        mime="text/csv",
                    )
                with col_exp2:
                    excel_bytes = exportar_excel(resultados, balanco_df)
                    st.download_button(
                        f"📊 {t['btn_excel']}",
                        data=excel_bytes,
                        file_name="hydromet_results.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                with col_exp3:
                    for idx, fig in enumerate(figs):
                        png_bytes = exportar_grafico(fig)
                        st.download_button(
                            t['btn_png'].format(n=idx+1),
                            data=png_bytes,
                            file_name=f"hydromet_stage_{idx+1}.png",
                            mime="image/png",
                            key=f"dl_png_{idx}",
                        )

                # Simulation parameters
                with st.expander(f"🔬 {t['details_header']}"):
                    st.json({
                        t['detail_engine']: f'PHREEQC v3 / {DB_LABELS[db_choice]}',
                        t['detail_reagent']: qual_reagente,
                        t['detail_increment']: '0.5 mmol/step',
                        t['detail_minerals']: quais_minerais,
                        t['detail_active']: metais_ativos,
                        t['detail_cascade']: ordem_cascata,
                        t['detail_ph']: ph_inicial,
                        t['detail_temp']: temp,
                    })

                # ---- v0.4: Economic Analysis ----
                with st.expander(t['econ_section_header'], expanded=True):
                    df_eco, metricas = calcular_custo_operacional(
                        resultados, quimica_bruta, preco_naoh, vazao_alim, densidade
                    )
                    col_e1, col_e2, col_e3 = st.columns(3)
                    with col_e1:
                        st.metric(t['econ_metric_naoh_h'],
                                  f"{metricas['naoh_total_g_L']:.2f} g/L")
                    with col_e2:
                        st.metric(t['econ_metric_cost_h'],
                                  f"${metricas['custo_total_usd_h']:.2f}")
                    with col_e3:
                        st.metric(t['econ_metric_cost_ano'],
                                  f"${metricas['custo_total_usd_ano']:,.0f}")
                    st.caption(t['econ_table_caption'])
                    col_map_eco = {
                        'Estágio':            t['econ_col_stage'],
                        'Metal':             t['econ_col_metal'],
                        'NaOH (g/L)':        t['econ_col_naoh_gL'],
                        'NaOH (kg/ton)':     t['econ_col_naoh_kgton'],
                        'Precipitado (g/L)': t['econ_col_precip'],
                        'Custo NaOH (USD/h)': t['econ_col_cost_h'],
                        'Custo (USD/kg metal)': t['econ_col_cost_kg'],
                    }
                    st.dataframe(
                        df_eco.rename(columns=col_map_eco),
                        use_container_width=True, hide_index=True,
                    )

                # ---- v0.4: Sensitivity Analysis ----
                if rodar_sens:
                    with st.expander(t['sens_section_header'], expanded=True):
                        alvo_sens = ordem_cascata[0] if ordem_cascata else metais_ativos[0]
                        prog_bar = st.progress(0.0)
                        with st.spinner(t['sens_spinner']):
                            df_sens = rodar_analise_sensibilidade(
                                fisico, quimica_bruta, qual_reagente,
                                quais_minerais, alvo_sens, database=db_choice,
                                callback=lambda p: prog_bar.progress(p),
                            )
                        prog_bar.empty()
                        _mostrar_sensitivity(df_sens, alvo_sens, t)

                # ---- v0.4: NaOH Optimization ----
                if rodar_optim:
                    with st.expander(t['optim_section_header'], expanded=True):
                        alvo_optim = ordem_cascata[0] if ordem_cascata else metais_ativos[0]
                        prog_bar2 = st.progress(0.0)
                        with st.spinner(t['optim_spinner']):
                            opt = otimizar_naoh(
                                fisico, quimica_bruta, qual_reagente,
                                quais_minerais, alvo_optim, database=db_choice,
                                constraint_pct=constraint_rec,
                                callback=lambda p: prog_bar2.progress(p),
                            )
                        prog_bar2.empty()
                        _mostrar_otimizacao(opt, constraint_rec, t)

            else:
                # ── SINGLE-STAGE MODE ─────────────────────
                df_unico = motor_titulacao_universal(
                    fisico, quimica_bruta, qual_reagente,
                    quais_minerais, alvo_simples,
                    database=db_choice,
                )

                st.success(t['single_success'])

                # Metrics
                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    st.metric(t['metric_ph'], f"{df_unico['pH'].iloc[-1]:.2f}")
                with col_m2:
                    st.metric(
                        t['metric_naoh'],
                        f"{df_unico['Reagente_Adicionado_mmol'].iloc[-1]:.1f} mmol",
                    )

                if len(df_unico) < 2:
                    st.warning(t['warn_precipitating'].format(target=alvo_simples))

                fig_unica = criar_grafico(
                    df_unico,
                    t['chart_title_single'].format(target=alvo_simples),
                    metais_ativos,
                )
                st.pyplot(fig_unica)

                # Mass balance (single stage)
                st.markdown("---")
                st.subheader(t['mass_balance_header'])
                balanco_single_df = calcular_balanco_massa(
                    quimica_bruta, [(alvo_simples, df_unico)]
                )
                col_map_single = {
                    'Estágio': t['col_stage'],
                    'Íon': t['col_ion'],
                    'Entrada (mmol)': t['col_input'],
                    'Saída (mmol)': t['col_output'],
                    'Precipitado (mmol)': t['col_precipitated'],
                    'Remoção (%)': t['col_removal'],
                }
                balanco_single_display = balanco_single_df.rename(columns=col_map_single)
                st.dataframe(
                    balanco_single_display.style.format({
                        t['col_input']: '{:.4f}',
                        t['col_output']: '{:.4f}',
                        t['col_precipitated']: '{:.4f}',
                        t['col_removal']: '{:.2f}%',
                    }),
                    use_container_width=True,
                    hide_index=True,
                )

                st.markdown("---")
                st.subheader(t['export_header'])
                col_e1, col_e2, col_e3 = st.columns(3)

                resultados_single = [(alvo_simples, df_unico)]
                with col_e1:
                    csv_bytes = exportar_csv(resultados_single)
                    st.download_button(
                        f"📄 {t['btn_csv']}",
                        data=csv_bytes,
                        file_name="hydromet_single_stage.csv",
                        mime="text/csv",
                    )
                with col_e2:
                    excel_bytes = exportar_excel(resultados_single)
                    st.download_button(
                        f"📊 {t['btn_excel']}",
                        data=excel_bytes,
                        file_name="hydromet_single_stage.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                with col_e3:
                    png_bytes = exportar_grafico(fig_unica)
                    st.download_button(
                        f"🖼️ {t['btn_png_single']}",
                        data=png_bytes,
                        file_name="hydromet_single_stage.png",
                        mime="image/png",
                    )

                with st.expander(f"🔬 {t['details_header']}"):
                    st.json({
                        t['detail_engine']: f'PHREEQC v3 / {DB_LABELS[db_choice]}',
                        t['detail_reagent']: qual_reagente,
                        t['detail_increment']: '0.5 mmol/step',
                        t['detail_minerals']: quais_minerais,
                        t['detail_active']: metais_ativos,
                        t['detail_target']: alvo_simples,
                        t['detail_ph']: ph_inicial,
                        t['detail_temp']: temp,
                    })

                # ---- v0.4: Economic Analysis ----
                with st.expander(t['econ_section_header'], expanded=True):
                    df_eco_s, metricas_s = calcular_custo_operacional(
                        [(alvo_simples, df_unico)], quimica_bruta,
                        preco_naoh, vazao_alim, densidade
                    )
                    col_es1, col_es2, col_es3 = st.columns(3)
                    with col_es1:
                        st.metric(t['econ_metric_naoh_h'],
                                  f"{metricas_s['naoh_total_g_L']:.2f} g/L")
                    with col_es2:
                        st.metric(t['econ_metric_cost_h'],
                                  f"${metricas_s['custo_total_usd_h']:.2f}")
                    with col_es3:
                        st.metric(t['econ_metric_cost_ano'],
                                  f"${metricas_s['custo_total_usd_ano']:,.0f}")
                    st.caption(t['econ_table_caption'])
                    col_map_eco_s = {
                        'Estágio':            t['econ_col_stage'],
                        'Metal':             t['econ_col_metal'],
                        'NaOH (g/L)':        t['econ_col_naoh_gL'],
                        'NaOH (kg/ton)':     t['econ_col_naoh_kgton'],
                        'Precipitado (g/L)': t['econ_col_precip'],
                        'Custo NaOH (USD/h)': t['econ_col_cost_h'],
                        'Custo (USD/kg metal)': t['econ_col_cost_kg'],
                    }
                    st.dataframe(
                        df_eco_s.rename(columns=col_map_eco_s),
                        use_container_width=True, hide_index=True,
                    )

                # ---- v0.4: Sensitivity Analysis ----
                if rodar_sens:
                    with st.expander(t['sens_section_header'], expanded=True):
                        prog_bar_s = st.progress(0.0)
                        with st.spinner(t['sens_spinner']):
                            df_sens_s = rodar_analise_sensibilidade(
                                fisico, quimica_bruta, qual_reagente,
                                quais_minerais, alvo_simples, database=db_choice,
                                callback=lambda p: prog_bar_s.progress(p),
                            )
                        prog_bar_s.empty()
                        _mostrar_sensitivity(df_sens_s, alvo_simples, t)

                # ---- v0.4: NaOH Optimization ----
                if rodar_optim:
                    with st.expander(t['optim_section_header'], expanded=True):
                        prog_bar_o = st.progress(0.0)
                        with st.spinner(t['optim_spinner']):
                            opt_s = otimizar_naoh(
                                fisico, quimica_bruta, qual_reagente,
                                quais_minerais, alvo_simples, database=db_choice,
                                constraint_pct=constraint_rec,
                                callback=lambda p: prog_bar_o.progress(p),
                            )
                        prog_bar_o.empty()
                        _mostrar_otimizacao(opt_s, constraint_rec, t)

        except Exception as e:
            st.error(t['error_title'])
            st.warning(t['error_detail'].format(e=e))
            with st.expander(t['error_trace']):
                st.exception(e)