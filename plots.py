"""plots.py - Matplotlib figures. The caller closes them."""

import matplotlib.pyplot as plt

from engine import METAL_REGISTRY, nome_limpo

_CORES = {nome_limpo(c): i['color'] for c, i in METAL_REGISTRY.items()}
AZUL, LARANJA = '#2B6CB0', '#DD6B20'


def _eixo(ax, titulo, x, y):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.set_title(titulo, fontsize=11, fontweight='bold')
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.grid(True, alpha=0.2, linewidth=0.5)


def titulacao(r, titulo, t):
    """Dissolved amount versus pH, with the operating point marked."""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for ion in r.entrada:
        ax.plot(r.df['pH'], r.df[f'{ion}_Dissolvido'], label=ion, color=_CORES[ion],
                linewidth=1.8, marker='o', markersize=2.2)
    ax.axvline(r.ph, color='#4A5568', linestyle='--', linewidth=1, label=t['op_point'])
    _eixo(ax, titulo, t['axis_x'], t['axis_y'])
    ax.legend(fontsize=8.5)
    fig.tight_layout()
    return fig


def otimizacao(o, t):
    """Impurity removal and protected-metal loss versus NaOH."""
    c = o['df_curva']
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(c['NaOH (mmol)'], c['Remoção impurezas (%)'], color=AZUL, label=t['removal'])
    ax.plot(c['NaOH (mmol)'], c['Perda alvo (%)'], color=LARANJA, label=t['loss'])
    if o['viavel']:
        ax.scatter([o['naoh_mmol']], [o['remocao_pct']], color='#1A202C', zorder=5,
                   label=f"{t['op_point']} (pH {o['ph']:.2f})")
    _eixo(ax, '', 'NaOH (mmol)', '%')
    ax.legend(fontsize=8.5)
    fig.tight_layout()
    return fig


def tornado(df, t):
    """Two panels. Color = size of the input change, side of zero = sign of the result."""
    fig, eixos = plt.subplots(1, 2, figsize=(12, 1.5 + 0.55 * df['Variável'].nunique()), sharey=True)
    ordem = (df.groupby('Variável')[['ΔRemoção (pp)', 'ΔPerda (pp)']]
             .agg(lambda s: s.abs().max()).max(axis=1).sort_values().index)
    cores = {-20: '#2C5282', -10: '#90CDF4', 10: '#FBD38D', 20: '#C05621'}
    altura = 0.8 / len(cores)
    for ax, col, titulo in zip(eixos, ('ΔRemoção (pp)', 'ΔPerda (pp)'), (t['removal'], t['loss'])):
        for k, (v, cor) in enumerate(cores.items()):
            s = df[df['Variação (%)'] == v].set_index('Variável')[col].reindex(ordem)
            ax.barh([i + (k - 1.5) * altura for i in range(len(ordem))], s, height=altura,
                    color=cor, label=f'{v:+d}%')
        ax.axvline(0, color='#4A5568', linewidth=0.9)
        _eixo(ax, titulo, t['delta_pp'], '')
    eixos[0].set_yticks(range(len(ordem)), list(ordem))
    eixos[1].legend(title=t['input_change'], fontsize=8, loc='lower right')
    fig.tight_layout()
    return fig
