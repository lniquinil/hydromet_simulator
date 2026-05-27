"""
sensitivity.py — Sensitivity Analysis and NaOH Optimization for the Hydromet Simulator.

Provides three functions:
- calcular_recuperacao: compute per-metal recovery (%) from a simulation DataFrame
- rodar_analise_sensibilidade: one-at-a-time parameter sweep, returns ΔRecovery per variable
- otimizar_naoh: grid search over initial pH to minimize NaOH given a recovery constraint
"""

import numpy as np
import pandas as pd

from engine import motor_titulacao_universal, nome_limpo, DB_PHREEQC


# =====================================================================
# HELPER — recovery from simulation output
# =====================================================================
def calcular_recuperacao(quimica_inicial: dict, ultima_linha: pd.Series) -> dict:
    """Calculates per-species removal (%) between feed and the last simulation step.

    Args:
        quimica_inicial: {phreeqc_key: mmol/L} — original feed concentrations
        ultima_linha: last row of a simulation DataFrame

    Returns:
        dict {element_symbol: removal_%}
    """
    rec = {}
    for ion, entrada in quimica_inicial.items():
        base = nome_limpo(ion)
        col = f'{base}_Dissolvido'
        if col in ultima_linha and entrada > 0:
            saida = float(ultima_linha[col])
            precipitado = max(0.0, entrada - saida)
            rec[base] = round(precipitado / entrada * 100, 2)
    return rec


# =====================================================================
# SENSITIVITY ANALYSIS — one-at-a-time parameter sweep
# =====================================================================
def rodar_analise_sensibilidade(
    parametros_base: dict,
    quimica_base: dict,
    titulante: str,
    minerais: list,
    alvo: str,
    database: str = DB_PHREEQC,
    variacoes: tuple = (-0.20, -0.10, 0.10, 0.20),
    callback=None,
) -> pd.DataFrame:
    """One-at-a-time sensitivity: varies each input parameter and measures recovery change.

    For each variable (pH, temperature, and each dissolved species concentration),
    applies the fractional changes defined in 'variacoes' and records the change
    in recovery (ΔRecovery in percentage points) for every active metal.

    Args:
        parametros_base: {'pH': float, 'temperature': float}
        quimica_base: {phreeqc_key: mmol/L}
        titulante: base reagent (e.g., 'NaOH')
        minerais: mineral phases to desaturate at each step
        alvo: protected species symbol (Smart Stop target, e.g., 'Al')
        database: PHREEQC database identifier
        variacoes: fractional deviations to apply (e.g., -0.10 = −10%)
        callback: optional callable(progress: float 0→1) for progress bar

    Returns:
        pd.DataFrame with columns:
            Variável, Variação (%), Rec_<metal>_base (%), Rec_<metal> (%), ΔRec_<metal> (pp)
    """
    # --- Base case ---
    df_base = motor_titulacao_universal(
        parametros_base, quimica_base, titulante, minerais, alvo, database=database,
    )
    rec_base = calcular_recuperacao(quimica_base, df_base.iloc[-1])
    metais = list(rec_base.keys())

    # Build variable list: physical params first, then concentrations
    variaveis = {
        'pH': ('fisica', 'pH', parametros_base['pH']),
        'Temperatura (°C)': ('fisica', 'temperature', parametros_base.get('temperature', 25.0)),
    }
    for k, v in quimica_base.items():
        label = f'[{nome_limpo(k)}]₀'
        variaveis[label] = ('quimica', k, v)

    total = len(variaveis) * len(variacoes)
    step = 0
    linhas = []

    for nome_var, (tipo, chave_original, valor_base) in variaveis.items():
        for var_frac in variacoes:
            novo = valor_base * (1 + var_frac)

            # Physical bounds
            if chave_original == 'pH':
                novo = max(0.01, min(13.9, novo))
            elif chave_original == 'temperature':
                novo = max(1.0, min(95.0, novo))
            else:
                novo = max(0.001, novo)

            # Build modified parameter sets
            params_mod = parametros_base.copy()
            quimica_mod = quimica_base.copy()

            if tipo == 'fisica':
                params_mod[chave_original] = novo
            else:
                quimica_mod[chave_original] = novo

            try:
                df_mod = motor_titulacao_universal(
                    params_mod, quimica_mod, titulante, minerais, alvo, database=database,
                )
                rec_mod = calcular_recuperacao(quimica_mod, df_mod.iloc[-1])
            except Exception:
                rec_mod = {m: float('nan') for m in metais}

            linha = {
                'Variável': nome_var,
                'Variação (%)': int(var_frac * 100),
            }
            for metal in metais:
                base_val = rec_base.get(metal, 0.0)
                mod_val = rec_mod.get(metal, float('nan'))
                delta = (round(mod_val - base_val, 2)
                         if not pd.isna(mod_val) else float('nan'))
                linha[f'Rec_{metal}_base (%)'] = base_val
                linha[f'Rec_{metal} (%)'] = mod_val
                linha[f'ΔRec_{metal} (pp)'] = delta
            linhas.append(linha)

            step += 1
            if callback:
                callback(step / total)

    return pd.DataFrame(linhas)


# =====================================================================
# NAOH OPTIMIZATION — grid search over initial pH
# =====================================================================
def otimizar_naoh(
    parametros_base: dict,
    quimica_base: dict,
    titulante: str,
    minerais: list,
    alvo: str,
    database: str = DB_PHREEQC,
    constraint_pct: float = 90.0,
    n_pontos: int = 25,
    callback=None,
) -> dict:
    """Grid search over initial pH to minimize NaOH while meeting a recovery constraint.

    Sweeps initial pH from parametros_base['pH'] up to pH 12, running the
    full titration for each point. Finds the operating point that minimizes
    NaOH consumption while achieving at least constraint_pct% recovery.

    Args:
        constraint_pct: minimum acceptable removal (%) for the target metal
        n_pontos: number of grid points in the pH sweep
        callback: optional callable(progress: float 0→1)

    Returns:
        dict with keys:
            'ph_otimo', 'naoh_otimo_mmol', 'recuperacao_otima_pct',
            'df_curva' (full sweep DataFrame), 'alvo'
    """
    alvo_base = nome_limpo(alvo) if '(' in alvo else alvo
    ph_ini = parametros_base.get('pH', 2.0)
    ph_max = min(ph_ini + 8.0, 12.0)
    ph_grid = np.linspace(ph_ini, ph_max, n_pontos)
    col_rec = f'Recuperação {alvo_base} (%)'

    pontos = []
    for i, ph in enumerate(ph_grid):
        params_mod = parametros_base.copy()
        params_mod['pH'] = float(ph)
        try:
            df_mod = motor_titulacao_universal(
                params_mod, quimica_base, titulante, minerais, alvo, database=database,
            )
            ultima = df_mod.iloc[-1]
            rec = calcular_recuperacao(quimica_base, ultima)
            rec_alvo = rec.get(alvo_base, 0.0)
            naoh = ultima['Reagente_Adicionado_mmol']
            pontos.append({
                'pH_inicial': round(float(ph), 3),
                'NaOH (mmol)': round(float(naoh), 2),
                col_rec: round(float(rec_alvo), 2),
            })
        except Exception:
            pass
        if callback:
            callback((i + 1) / n_pontos)

    if not pontos:
        return {
            'ph_otimo': None, 'naoh_otimo_mmol': None,
            'recuperacao_otima_pct': None, 'df_curva': pd.DataFrame(), 'alvo': alvo_base,
        }

    df_curva = pd.DataFrame(pontos)
    df_ok = df_curva[df_curva[col_rec] >= constraint_pct]

    if df_ok.empty:
        # No point meets constraint — return the highest-recovery point
        melhor = df_curva.loc[df_curva[col_rec].idxmax()]
    else:
        # Among feasible points, minimize NaOH
        melhor = df_ok.loc[df_ok['NaOH (mmol)'].idxmin()]

    return {
        'ph_otimo': melhor['pH_inicial'],
        'naoh_otimo_mmol': melhor['NaOH (mmol)'],
        'recuperacao_otima_pct': melhor[col_rec],
        'df_curva': df_curva,
        'alvo': alvo_base,
    }
