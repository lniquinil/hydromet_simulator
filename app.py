"""app.py - Streamlit interface. All computation lives in the other modules."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import streamlit as st

import plots
import precompute
from economics import calcular_custo_operacional, sensibilidade_preco
from engine import (
    DB_LABELS, ENGINE_VERSION, METAL_REGISTRY, PARADA_LIMITE, PARADA_SMART_STOP, PARADA_TEMPO,
    PH_TETO_PADRAO, calcular_balanco_global, calcular_balanco_massa, nome_limpo,
    obter_minerais, rodar_circuito_cascata,
)
from export import exportar_csv, exportar_excel, exportar_grafico
from locales import STRINGS
from presets import COMPOSITION_PRESETS
from sensitivity import otimizar_naoh, rodar_analise_sensibilidade

st.set_page_config(page_title='Hydromet Simulator', page_icon='⚗️', layout='wide')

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
# SIDEBAR
# ==========================================
lang = st.sidebar.selectbox("🌐 Language / Idioma", ['en', 'pt'], key='lang',
                            format_func=lambda x: {'en': 'English', 'pt': 'Português (BR)'}[x])
t = STRINGS[lang]
sb = st.sidebar
sb.markdown("---")


def _aplicar_preset():
    """Copy the whole preset (pH, temperature, species, concentrations) into the widgets."""
    p = COMPOSITION_PRESETS.get(st.session_state['preset'])
    if p is None:
        return
    st.session_state['ph'] = p['pH']
    st.session_state['temp'] = p['temp']
    for c, info in METAL_REGISTRY.items():
        st.session_state[f'chk_{c}'] = c in p['quimica']
        st.session_state[f'conc_{c}'] = p['quimica'].get(c, info['default_mmol'])


sb.subheader(t['preset_header'])
sb.caption(t['preset_caption'])
preset = sb.selectbox(t['preset_header'], ['none', *COMPOSITION_PRESETS], key='preset',
                      format_func=lambda k: t[f'preset_{k}'], on_change=_aplicar_preset,
                      label_visibility='collapsed')
if preset != 'none':
    sb.caption(f"📌 {t[f'preset_{preset}_desc']}")

db = sb.radio(t['db_toggle_label'], list(DB_LABELS), format_func=DB_LABELS.get,
              key='db', help=t['db_toggle_help'])

sb.markdown("---")
sb.header(t['sidebar_header'])
st.session_state.setdefault('ph', 2.0)
st.session_state.setdefault('temp', 25.0)
ph = sb.slider(t['ph_label'], 0.0, 7.0, step=0.1, key='ph')
temp = sb.number_input(t['temp_label'], 0.0, 100.0, key='temp')

quimica = {}
for grupo, titulo in (('base', 'species'), ('ree', 'ree')):
    sb.markdown("---")
    sb.subheader(t[f'{titulo}_header'])
    sb.caption(t[f'{titulo}_caption'])
    for c, info in METAL_REGISTRY.items():
        if info['grupo'] != grupo:
            continue
        st.session_state.setdefault(f'chk_{c}', info['ativo_padrao'])
        # reatribuir evita que o Streamlit descarte o valor de um campo escondido
        st.session_state[f'conc_{c}'] = st.session_state.get(f'conc_{c}', info['default_mmol'])
        if sb.checkbox(info[f'label_{lang}'], key=f'chk_{c}'):
            quimica[c] = sb.number_input(
                t['conc_label'].format(symbol=info['label_curto']), min_value=0.01,
                step=0.1 if grupo == 'ree' else 0.5, key=f'conc_{c}')

sb.markdown("---")
sb.subheader(t['plant_header'])
opcoes = [nome_limpo(c) for c in quimica if c != 'S(6)']
if sb.checkbox(t['cascade_toggle'], key='cascata'):
    sb.caption(t['cascade_caption'])
    alvos = sb.multiselect(t['cascade_order_label'], opcoes, default=opcoes[:2])
else:
    alvo = sb.selectbox(t['single_target_label'], opcoes,
                        index=opcoes.index('Al') if 'Al' in opcoes else 0)
    alvos = [alvo] if alvo else []

perda_pct = sb.slider(t['loss_label'], 0.5, 20.0, 1.0, 0.5, help=t['loss_help'])
ph_teto = sb.slider(t['ceiling_label'], 7.0, 13.5, PH_TETO_PADRAO, 0.5)

sb.markdown("---")
sb.subheader(t['econ_header'])
preco = sb.number_input(t['econ_naoh_price'], 0.01, value=0.50, step=0.05, key='preco')
vazao = sb.number_input(t['econ_flow'], 0.1, value=10.0, step=1.0)
densidade = sb.number_input(t['econ_density'], 0.5, value=1.05, step=0.01)
metal_ref = sb.selectbox(t['econ_ref'], opcoes, index=opcoes.index(alvos[-1]) if alvos else 0,
                         help=t['econ_ref_help']) if opcoes else None
teor = sb.number_input(t['econ_grade'], 0.01, 100.0, value=1.0, step=0.1)
extracao = sb.number_input(t['econ_extraction'], 1.0, 100.0, value=90.0, step=1.0)

# ==========================================
# HEADER
# ==========================================
st.markdown(f"""
<div class="header-banner">
    <div class="header-title">Hydromet Simulator
        <span class="header-version">v{ENGINE_VERSION}</span></div>
    <div class="header-subtitle">{t['app_subtitle'].replace('*', '')}</div>
    <div class="header-badges">
        <span class="header-badge"><span class="header-badge-dot"></span>PHREEQC / {DB_LABELS[db]}</span>
        <span class="header-badge"><span class="header-badge-dot"></span>{t['badge_species'].format(n=len(METAL_REGISTRY))}</span>
        <span class="header-badge"><span class="header-badge-dot"></span>CSV / Excel / PNG</span>
    </div>
</div>
""", unsafe_allow_html=True)
with st.expander(f"📖 {t['methodology_header']}"):
    st.markdown(t['methodology_text'])


# ==========================================
# CACHED COMPUTATION
# Parâmetros como tuplas: entram na chave do cache. O preço do NaOH fica fora.
# ==========================================
@st.cache_data(show_spinner=False, max_entries=50)
def simular(ph, temp, quimica, alvos, db, perda_pct, ph_teto, versao):
    q = dict(quimica)
    return rodar_circuito_cascata(
        {'pH': ph, 'temperature': temp}, q, 'NaOH', obter_minerais(q, db), list(alvos),
        database=db, perda_max=perda_pct / 100, ph_teto=ph_teto)


@st.cache_data(show_spinner=False, max_entries=50)
def otimizar(ph, temp, quimica, alvo, db, perda_pct, ph_teto, versao):
    q, params = dict(quimica), {'pH': ph, 'temperature': temp}
    if ph_teto == PH_TETO_PADRAO:
        pronto = precompute.ler(precompute.chave('otim', params, q, alvo, db, perda_pct))
        if pronto:
            return {**pronto[0], 'df_curva': pronto[1]}
    return otimizar_naoh(params, q, 'NaOH', obter_minerais(q, db), alvo, database=db,
                         perda_max_pct=perda_pct, ph_teto=ph_teto)


@st.cache_data(show_spinner=False, max_entries=50)
def sensibilidade(ph, temp, quimica, alvo, db, perda_pct, ph_teto, ph_corte, versao):
    q, params = dict(quimica), {'pH': ph, 'temperature': temp}
    if ph_teto == PH_TETO_PADRAO:
        pronto = precompute.ler(precompute.chave('sens', params, q, alvo, db, perda_pct))
        if pronto:
            return pronto
    return rodar_analise_sensibilidade(params, q, 'NaOH', obter_minerais(q, db), alvo,
                                       ph_corte, database=db)


def mostrar_fig(fig):
    """Draw a figure and release it."""
    st.pyplot(fig)
    plt.close(fig)


def tabela(df):
    """Show a table with headers and stage roles in the current language."""
    df = df.rename(columns={c: t['cols'].get(c, c) for c in df.columns})
    num = {c: '{:.4g}' for c in df.select_dtypes('number').columns}
    st.dataframe(df.style.format(num, na_rep='—'), width='stretch', hide_index=True)


# ==========================================
# RUN
# ==========================================
if len(quimica) < 2:
    st.warning(t['warn_min_species'])
elif not alvos:
    st.warning(t['warn_min_stages'])
if st.button(f"▶  {t['run_button']}", type='primary', disabled=len(quimica) < 2 or not alvos):
    st.session_state['pedido'] = dict(
        ph=ph, temp=temp, quimica=tuple(quimica.items()), db=db, perda_pct=perda_pct,
        ph_teto=ph_teto, versao=ENGINE_VERSION)
    st.session_state['pedido_alvos'] = tuple(alvos)

pedido = st.session_state.get('pedido')
if pedido is None:
    st.stop()
alvos_p = st.session_state['pedido_alvos']
entrada_atual = dict(ph=ph, temp=temp, quimica=tuple(quimica.items()), db=db,
                     perda_pct=perda_pct, ph_teto=ph_teto, versao=ENGINE_VERSION)
if entrada_atual != pedido or tuple(alvos) != alvos_p:
    st.info(t['stale'])

try:
    with st.spinner(t['spinner_text']):
        tanques = simular(alvos=alvos_p, **pedido)
except Exception as erro:
    st.error(t['error_title'])
    st.exception(erro)
    st.stop()

if any(r.motivo in (PARADA_LIMITE, PARADA_TEMPO) for r in tanques):
    st.error(t['finished_incomplete'])
else:
    st.success(t['finished_ok'].format(n=len(tanques)))
for i, r in enumerate(tanques, start=1):
    texto = f"**T{i} ({r.alvo})**: " + t[f'stop_{r.motivo}']
    (st.caption if r.motivo == PARADA_SMART_STOP else st.warning)(texto)

for col, (i, r) in zip(st.columns(len(tanques)), enumerate(tanques, start=1)):
    col.metric(t['stage_metric_label'].format(n=i, target=r.alvo), f'pH {r.ph:.2f}',
               f'{r.naoh_mmol:.2f} mmol NaOH', delta_color='off')

aba_g, aba_b, aba_e, aba_o, aba_s, aba_d = st.tabs(t['tabs'])

with aba_g:
    for i, r in enumerate(tanques, start=1):
        fig = plots.titulacao(r, t['chart_title'].format(n=i, target=r.alvo), t)
        st.download_button(t['btn_png'].format(n=i), exportar_grafico(fig),
                           f'hydromet_T{i}.png', 'image/png', key=f'png{i}')
        mostrar_fig(fig)

balanco, balanco_g = calcular_balanco_massa(tanques), calcular_balanco_global(tanques)
with aba_b:
    st.subheader(t['mb_global'])
    tabela(balanco_g)
    st.subheader(t['mb_stage'])
    st.caption(t['mb_terms'])
    tabela(balanco)
    c1, c2 = st.columns(2)
    c1.download_button(t['btn_csv'], exportar_csv(tanques), 'hydromet.csv', 'text/csv')
    c2.download_button(t['btn_excel'], exportar_excel(tanques, balanco, balanco_g),
                       'hydromet.xlsx')

with aba_e:
    ref = metal_ref if metal_ref in tanques[0].entrada else None
    df_eco, g = calcular_custo_operacional(tanques, preco, vazao, densidade, ref, teor, extracao)

    def _f(v, fmt='{:,.2f}'):
        return '—' if v is None else fmt.format(v)

    m = st.columns(3)
    m[0].metric(t['econ_naoh'], f"{g['naoh_g_L']:.2f} g/L")
    m[1].metric(t['econ_h'], f"${g['custo_usd_h']:.2f}")
    m[2].metric(t['econ_ano'], f"${g['custo_usd_ano']:,.0f}")
    m = st.columns(3)
    m[0].metric(t['econ_kg_ore'], _f(g['naoh_kg_t_minerio']))
    m[1].metric(t['econ_usd_ore'], _f(g['custo_usd_t_minerio']))
    m[2].metric(t['econ_usd_rec'].format(m=ref), _f(g['custo_usd_kg_recuperado']))
    st.caption(t['econ_note'])
    tabela(df_eco)
    st.subheader(t['econ_price_sens'])
    tabela(sensibilidade_preco(g['custo_usd_h'], preco))
    st.download_button(t['btn_csv'], df_eco.to_csv(index=False).encode('utf-8-sig'),
                       'hydromet_opex.csv', 'text/csv', key='csv_eco')

alvo_an = alvos_p[0]
with aba_o:
    st.caption(t['opt_caption'].format(alvo=alvo_an))
    if st.checkbox(t['opt_run'], key='run_opt'):
        with st.spinner(t['spinner_text']):
            o = otimizar(alvo=alvo_an, **pedido)
        if o['viavel']:
            st.success(t['opt_ok'].format(**{k: o[k] for k in
                       ('ph', 'naoh_mmol', 'remocao_pct', 'perda_pct')}, alvo=alvo_an))
        else:
            st.warning(t['opt_nok'].format(alvo=alvo_an))
        mostrar_fig(plots.otimizacao(o, t))
        st.download_button(t['btn_csv'], o['df_curva'].to_csv(index=False).encode('utf-8-sig'),
                           'hydromet_optimization.csv', 'text/csv', key='csv_opt')

with aba_s:
    st.caption(t['sens_caption'].format(alvo=alvo_an))
    if st.checkbox(t['sens_run'], key='run_sens'):
        with st.spinner(t['spinner_text']):
            o = otimizar(alvo=alvo_an, **pedido)
            res = (sensibilidade(alvo=alvo_an, ph_corte=o['ph'], **pedido)
                   if o['viavel'] else None)
        if res is None:
            st.warning(t['opt_nok'].format(alvo=alvo_an))
        else:
            base_s, df_s = res
            st.write(t['sens_base'].format(**base_s))
            mostrar_fig(plots.tornado(df_s, t))
            tabela(df_s)
            st.download_button(t['btn_csv'], df_s.to_csv(index=False).encode('utf-8-sig'),
                               'hydromet_sensitivity.csv', 'text/csv', key='csv_sens')

with aba_d:
    q_p = dict(pedido['quimica'])
    st.json({'engine': f"PHREEQC / {pedido['db']}", 'engine_version': ENGINE_VERSION,
             'titrant': 'NaOH', 'phases': obter_minerais(q_p, pedido['db']),
             'feed_mmol_per_kgw': q_p, 'stages': list(alvos_p), 'inlet_pH': pedido['ph'],
             'temperature_C': pedido['temp'], 'max_loss_pct': pedido['perda_pct'],
             'pH_ceiling': pedido['ph_teto'], 'stop_reasons': [r.motivo for r in tanques]})
