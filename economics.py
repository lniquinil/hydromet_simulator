"""
economics.py - NaOH cost (OPEX) for the Hydromet Simulator.

Amounts per kg of water are treated as per litre (dilute solution).
"""

import pandas as pd

_PM_NAOH = 39.997  # g/mol

PESOS_ATOMICOS = {
    'Fe': 55.845, 'Al': 26.982, 'Ca': 40.078, 'Mg': 24.305, 'Mn': 54.938,
    'Zn': 65.38, 'Cu': 63.546, 'S': 32.06, 'La': 138.905, 'Ce': 140.116,
    'Pr': 140.908, 'Nd': 144.242, 'Sm': 150.36, 'Y': 88.906,
}

# OH- por mol de hidróxido precipitado. Ca sai como gesso: não consome OH-.
EQUIVALENTES_OH = {'Fe': 3, 'Al': 3, 'Mg': 2, 'Mn': 2, 'Zn': 2, 'Cu': 2,
                   'La': 3, 'Ce': 3, 'Pr': 3, 'Nd': 3, 'Sm': 3, 'Y': 3}


def calcular_custo_operacional(tanques, preco_naoh_usd_kg=0.50, vazao_m3h=10.0,
                               densidade_kg_L=1.05, metal_ref=None, teor_pct=1.0,
                               extracao_pct=90.0):
    """Compute NaOH cost per stage, per precipitated metal and per tonne of ore.

    Each stage's cost is split among precipitated metals by the OH- they consume,
    so rows add up to the stage total. A stage that precipitates no hydroxide keeps
    its cost in a 'sem precipitado' row. Ore basis: `metal_ref` was leached from ore
    of grade teor_pct at extracao_pct, which sets the solution volume per tonne.

    Returns:
        (DataFrame per stage and metal, dict of totals)
    """
    linhas, naoh_mmol_total = [], 0.0
    for i, r in enumerate(tanques, start=1):
        estagio = f'T{i} ({r.alvo})'
        naoh_mmol_total += r.naoh_mmol
        # mmol/L = mol/m3
        custo_h = r.naoh_mmol * _PM_NAOH / 1000 * vazao_m3h * preco_naoh_usd_kg
        saida = r.saida
        prec = {k: max(0.0, r.entrada[k] - saida[k]) for k in r.entrada if k != 'S'}
        peso = {k: v * EQUIVALENTES_OH.get(k, 0) for k, v in prec.items()}
        soma = sum(peso.values())
        for k, mmol in prec.items():
            frac = peso[k] / soma if soma > 1e-6 else 0.0
            kgh = mmol * PESOS_ATOMICOS[k] / 1e6 * vazao_m3h * 1000
            linhas.append({
                'Estágio': estagio, 'Metal': k,
                'Precipitado (g/L)': mmol * PESOS_ATOMICOS[k] / 1000,
                'Custo alocado (USD/h)': custo_h * frac,
                'Custo (USD/kg precipitado)':
                    custo_h * frac / kgh if kgh > 1e-4 and frac > 0 else None,
            })
        if soma <= 1e-6 and custo_h > 0:
            linhas.append({'Estágio': estagio, 'Metal': 'sem precipitado',
                           'Precipitado (g/L)': 0.0, 'Custo alocado (USD/h)': custo_h,
                           'Custo (USD/kg precipitado)': None})

    naoh_kg_m3 = naoh_mmol_total * _PM_NAOH / 1000  # g/L = kg/m3
    custo_h = naoh_kg_m3 * vazao_m3h * preco_naoh_usd_kg
    g = {
        'naoh_g_L': naoh_kg_m3, 'naoh_kg_h': naoh_kg_m3 * vazao_m3h,
        'naoh_kg_t_solucao': naoh_kg_m3 / densidade_kg_L,
        'custo_usd_h': custo_h, 'custo_usd_ano': custo_h * 8760,
        'm3_por_t_minerio': None, 'naoh_kg_t_minerio': None,
        'custo_usd_t_minerio': None, 'custo_usd_kg_recuperado': None,
    }
    if metal_ref:
        kg_m3 = tanques[0].entrada[metal_ref] * PESOS_ATOMICOS[metal_ref] / 1000
        m3_t = 1000 * teor_pct / 100 * extracao_pct / 100 / kg_m3
        g['m3_por_t_minerio'] = m3_t
        g['naoh_kg_t_minerio'] = naoh_kg_m3 * m3_t
        g['custo_usd_t_minerio'] = g['naoh_kg_t_minerio'] * preco_naoh_usd_kg
        rec_kgh = tanques[-1].saida[metal_ref] * PESOS_ATOMICOS[metal_ref] / 1000 * vazao_m3h
        if rec_kgh > 1e-4:
            g['custo_usd_kg_recuperado'] = custo_h / rec_kgh
    return pd.DataFrame(linhas), g


def sensibilidade_preco(custo_usd_h, preco, variacoes=(-0.5, -0.2, 0, 0.2, 0.5)):
    """OPEX at other NaOH prices (linear)."""
    return pd.DataFrame([{
        'NaOH (USD/kg)': preco * (1 + v), 'OPEX (USD/h)': custo_usd_h * (1 + v),
        'OPEX (USD/ano)': custo_usd_h * (1 + v) * 8760} for v in variacoes])
