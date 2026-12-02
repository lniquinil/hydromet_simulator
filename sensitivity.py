"""
sensitivity.py - NaOH optimizer and sensitivity analysis.

Both use the definitions of engine.py: impurity removal and protected-metal loss.
"""

import pandas as pd

from engine import (
    DB_PHREEQC, PH_TETO_PADRAO, TEMPO_MAX_PADRAO_S, motor_titulacao_universal,
    nome_limpo, perda_alvo, remocao_impurezas,
)

# Ganho de remoção (pontos percentuais) abaixo do qual não vale gastar mais base
TOLERANCIA_PP = 0.1


def _curva(r) -> pd.DataFrame:
    """Impurity removal and protected-metal loss along one titration."""
    linhas = []
    for _, row in r.df.iterrows():
        saida = {i: row[f'{i}_Dissolvido'] for i in r.entrada}
        linhas.append({
            'pH': row['pH'], 'NaOH (mmol)': row['Reagente_Adicionado_mmol'],
            'Remoção impurezas (%)': remocao_impurezas(r.entrada, saida, r.alvo),
            'Perda alvo (%)': perda_alvo(r.entrada, saida, r.alvo),
        })
    return pd.DataFrame(linhas)


def otimizar_naoh(parametros_base, quimica_base, titulante, minerais, alvo,
                  database: str = DB_PHREEQC, perda_max_pct: float = 1.0,
                  ph_teto: float = PH_TETO_PADRAO,
                  tempo_max_s: float = TEMPO_MAX_PADRAO_S) -> dict:
    """Maximize impurity removal subject to a maximum protected-metal loss.

    One titration from the real inlet pH visits every dose, so all the NaOH is
    counted. Among points within TOLERANCIA_PP of the best removal, the one using
    the least NaOH wins. 'Pareto' marks points no other point beats on both NaOH
    and removal.

    Returns:
        dict: viavel, ph, naoh_mmol, remocao_pct, perda_pct, motivo, alvo, df_curva
    """
    comum = dict(database=database, ph_teto=ph_teto, tempo_max_s=tempo_max_s)
    r = motor_titulacao_universal(parametros_base, quimica_base, titulante, minerais, alvo,
                                  perda_max=perda_max_pct / 100, **comum)
    curva = _curva(r)
    rem = curva['Remoção impurezas (%)']
    curva['Pareto'] = rem > rem.cummax().shift(fill_value=-1.0) + 1e-9
    ok = curva[curva['Perda alvo (%)'] <= perda_max_pct + 1e-9]
    if r.motivo == 'alvo_saturado':
        ok = ok.iloc[:0]        # a alimentação já perde alvo antes de qualquer base
    saida = {'alvo': nome_limpo(alvo), 'motivo': r.motivo, 'df_curva': curva}
    if ok.empty:
        return {**saida, 'viavel': False, 'ph': None, 'naoh_mmol': None,
                'remocao_pct': None, 'perda_pct': None}
    bons = ok[ok['Remoção impurezas (%)'] >= ok['Remoção impurezas (%)'].max() - TOLERANCIA_PP]
    m = bons.loc[bons['NaOH (mmol)'].idxmin()]
    return {**saida, 'viavel': True, 'ph': float(m['pH']), 'naoh_mmol': float(m['NaOH (mmol)']),
            'remocao_pct': float(m['Remoção impurezas (%)']),
            'perda_pct': float(m['Perda alvo (%)'])}


def _ate_ph(params, quimica, titulante, minerais, alvo, ph_corte, database, tempo_max_s):
    """Dose up to a fixed cutoff pH with the Smart Stop off (loss is an output)."""
    r = motor_titulacao_universal(
        params, quimica, titulante, minerais, alvo, database=database,
        perda_max=1.0, ph_teto=ph_corte, tempo_max_s=tempo_max_s)
    return (remocao_impurezas(r.entrada, r.saida, alvo),
            perda_alvo(r.entrada, r.saida, alvo), r.naoh_mmol, r.motivo)


def rodar_analise_sensibilidade(parametros_base, quimica_base, titulante, minerais, alvo,
                                ph_corte: float, database: str = DB_PHREEQC,
                                variacoes=(-0.20, -0.10, 0.10, 0.20), callback=None,
                                tempo_max_s: float = TEMPO_MAX_PADRAO_S):
    """Vary cutoff pH, temperature and each concentration, one at a time.

    The cutoff pH stays fixed while the feed changes, as with a plant controller.

    Returns:
        (base dict, DataFrame with impurity removal, loss, NaOH and their changes)
    """
    temp = parametros_base.get('temperature', 25.0)
    rem0, per0, na0, _ = _ate_ph(parametros_base, quimica_base, titulante, minerais,
                                 alvo, ph_corte, database, tempo_max_s)
    casos = [('pH de corte', None, ph_corte), ('Temperatura (°C)', None, temp)]
    casos += [(f'[{nome_limpo(k)}]₀', k, v) for k, v in quimica_base.items()]

    linhas, total = [], len(casos) * len(variacoes)
    for nome, chave, valor in casos:
        for frac in variacoes:
            novo = valor * (1 + frac)
            p, q, corte = dict(parametros_base), dict(quimica_base), ph_corte
            if nome == 'pH de corte':
                novo = corte = min(13.0, novo)
            elif chave is None:
                novo = p['temperature'] = max(0.0, min(100.0, novo))
            else:
                q[chave] = novo
            rem, per, na, motivo = _ate_ph(p, q, titulante, minerais, alvo, corte,
                                           database, tempo_max_s)
            linhas.append({
                'Variável': nome, 'Variação (%)': round(frac * 100), 'Valor': novo,
                'Remoção impurezas (%)': rem, 'Perda alvo (%)': per, 'NaOH (mmol)': na,
                'ΔRemoção (pp)': rem - rem0, 'ΔPerda (pp)': per - per0,
                'Parada': motivo,
            })
            if callback:
                callback(len(linhas) / total)
    return ({'ph_corte': ph_corte, 'remocao_pct': rem0, 'perda_pct': per0, 'naoh_mmol': na0},
            pd.DataFrame(linhas))
