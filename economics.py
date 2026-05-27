"""
economics.py — OPEX Calculation for the Hydromet Simulator.

Converts per-stage NaOH consumption and metal recovery (in mmol/L) into
engineering cost metrics: g/L, kg/h, USD/h, USD/kg of recovered metal,
and annualized OPEX.
"""

import pandas as pd

from engine import nome_limpo

# Molecular weight of NaOH (g/mol)
_PM_NAOH = 40.0

# Atomic/molecular weights (g/mol) — IUPAC 2021
PESOS_ATOMICOS: dict[str, float] = {
    'Fe': 55.845,
    'Al': 26.982,
    'Ca': 40.078,
    'Mg': 24.305,
    'Mn': 54.938,
    'Zn': 65.38,
    'Cu': 63.546,
    'S':  32.06,
    'La': 138.905,
    'Ce': 140.116,
    'Pr': 140.908,
    'Nd': 144.242,
    'Sm': 150.360,
    'Y':  88.906,
}


def calcular_custo_operacional(
    resultados_tanques: list,
    quimica_inicial: dict,
    preco_naoh_usd_kg: float = 0.50,
    vazao_m3h: float = 10.0,
    densidade_kg_L: float = 1.05,
) -> tuple:
    """Calculate per-stage OPEX from simulation results.

    Converts simulation outputs (mmol/L) into industrial cost metrics using
    the provided feed flow rate and NaOH unit price.

    Args:
        resultados_tanques: list of (alvo, DataFrame) from cascade or single-stage run
        quimica_inicial: {phreeqc_key: mmol/L} — original feed composition
        preco_naoh_usd_kg: NaOH purchase price (USD/kg)
        vazao_m3h: volumetric feed flow rate (m³/h)
        densidade_kg_L: feed solution density (kg/L), default 1.05

    Returns:
        Tuple (df_estagios, metricas_globais):
        - df_estagios (pd.DataFrame): per-stage, per-metal cost breakdown
        - metricas_globais (dict): totals and annualized costs
    """
    vazao_Lh = vazao_m3h * 1000.0  # m³/h → L/h

    linhas = []
    naoh_total_mmol = 0.0
    entrada_atual = {nome_limpo(k): v for k, v in quimica_inicial.items()}

    for i, (alvo, df) in enumerate(resultados_tanques, start=1):
        ultima = df.iloc[-1]
        naoh_mmol = float(ultima['Reagente_Adicionado_mmol'])
        naoh_total_mmol += naoh_mmol

        # NaOH mass flow
        naoh_gL   = naoh_mmol * _PM_NAOH / 1000.0   # g/L
        naoh_kg_ton = naoh_gL / densidade_kg_L        # kg NaOH / ton solution
        naoh_kgh  = naoh_gL * vazao_Lh / 1000.0      # kg NaOH/h
        custo_usdh = naoh_kgh * preco_naoh_usd_kg     # USD/h

        for ion_base, entrada_mmol in entrada_atual.items():
            col = f'{ion_base}_Dissolvido'
            saida_mmol = float(ultima[col]) if col in ultima else entrada_mmol
            precip_mmol = max(0.0, entrada_mmol - saida_mmol)

            pm = PESOS_ATOMICOS.get(ion_base, 50.0)
            precip_gL  = precip_mmol * pm / 1000.0    # g/L
            precip_kgh = precip_gL * vazao_Lh / 1000.0  # kg/h

            custo_kg_metal = (
                round(custo_usdh / precip_kgh, 2) if precip_kgh > 1e-9 else None
            )

            linhas.append({
                'Estágio':           f'T{i} (proteger {alvo})',
                'Metal':             ion_base,
                'NaOH (mmol/L)':     round(naoh_mmol, 2),
                'NaOH (g/L)':        round(naoh_gL, 3),
                'NaOH (kg/ton)':     round(naoh_kg_ton, 4),
                'Precipitado (g/L)': round(precip_gL, 4),
                'Custo NaOH (USD/h)':  round(custo_usdh, 3),
                'Custo (USD/kg metal)': custo_kg_metal,
            })

        # Update feed for next stage
        nova = {}
        for ion_base in list(entrada_atual.keys()):
            col = f'{ion_base}_Dissolvido'
            if col in ultima:
                nova[ion_base] = float(ultima[col])
        entrada_atual = nova

    df_estagios = pd.DataFrame(linhas)

    # Global metrics
    naoh_total_gL   = naoh_total_mmol * _PM_NAOH / 1000.0
    naoh_total_kgh  = naoh_total_gL * vazao_Lh / 1000.0
    custo_total_usdh = naoh_total_kgh * preco_naoh_usd_kg

    metricas_globais = {
        'naoh_total_mmol_L':   round(naoh_total_mmol, 2),
        'naoh_total_g_L':      round(naoh_total_gL, 3),
        'naoh_total_kg_h':     round(naoh_total_kgh, 3),
        'custo_total_usd_h':   round(custo_total_usdh, 3),
        'custo_total_usd_ano': round(custo_total_usdh * 8760, 0),
        'vazao_m3h':           vazao_m3h,
        'preco_naoh_usd_kg':   preco_naoh_usd_kg,
    }

    return df_estagios, metricas_globais
