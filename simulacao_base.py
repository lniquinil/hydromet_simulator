"""
simulacao_base.py — Versão CLI do Hydromet Simulator.

Wrapper de linha de comando que importa o motor de engine.py
e executa uma simulação de exemplo com saída no terminal + gráficos matplotlib.
"""

import matplotlib.pyplot as plt
from engine import (
    METAL_REGISTRY, motor_titulacao_universal, rodar_circuito_cascata,
    obter_minerais, nome_limpo,
)


def plotar_resultados(df, titulo="Simulação", ions_para_plotar=None):
    """Plota concentração dissolvida vs pH no terminal (matplotlib show)."""
    plt.figure(figsize=(10, 5))

    if ions_para_plotar is None:
        colunas_alvo = [col for col in df.columns if col.endswith('_Dissolvido')]
    else:
        colunas_alvo = [
            f"{ion}_Dissolvido" for ion in ions_para_plotar
            if f"{ion}_Dissolvido" in df.columns
        ]

    # Busca cores do METAL_REGISTRY por label_curto
    mapa_cores = {}
    for info in METAL_REGISTRY.values():
        mapa_cores[info['label_curto']] = info['color']

    for coluna in colunas_alvo:
        nome_ion = coluna.replace('_Dissolvido', '')
        cor = mapa_cores.get(nome_ion, '#333333')
        plt.plot(df['pH'], df[coluna], label=nome_ion, color=cor, linewidth=2.5)

    plt.title(titulo, fontsize=14)
    plt.xlabel('pH da Solução', fontsize=12)
    plt.ylabel('Concentração (mmol)', fontsize=12)
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.show()


# ==========================================
# EXECUÇÃO — Protegida por __name__ guard
# ==========================================
if __name__ == '__main__':
    print("=" * 60)
    print("  HYDROMET SIMULATOR — Simulação CLI")
    print("=" * 60)

    # Parâmetros físicos
    fisico = {'pH': 2.0, 'temperature': 25.0}

    # Composição da água bruta
    quimica_bruta = {
        'Fe(3)': 10.0,  # Ferro — precipita primeiro
        'Al': 5.0,      # Alumínio — precipita segundo
        'Mg': 3.0,      # Magnésio — precipita por último
        'S(6)': 50.0,   # Sulfato — ânion de fundo
    }

    qual_reagente = 'NaOH'

    # Minerais derivados automaticamente
    metais_ativos = list(quimica_bruta.keys())
    quais_minerais = obter_minerais(metais_ativos)

    print(f"\nMetais ativos: {metais_ativos}")
    print(f"Minerais esperados: {quais_minerais}")
    print(f"Reagente: {qual_reagente}")

    # Estágio 1: Salva o Alumínio (Ferro vira lodo)
    # Estágio 2: Salva o Magnésio (Alumínio vira lodo)
    ordem_de_cascata = ['Al', 'Mg']

    resultados = rodar_circuito_cascata(
        fisico, quimica_bruta, qual_reagente, quais_minerais, ordem_de_cascata,
    )

    # Íons para plotar
    ions_plot = ['Fe', 'Al', 'Mg']

    for i, (alvo, df) in enumerate(resultados, start=1):
        print(f"\n--- Tanque {i}: Salvando {alvo} ---")
        print(f"  pH final: {df['pH'].iloc[-1]:.2f}")
        print(f"  NaOH total: {df['Reagente_Adicionado_mmol'].iloc[-1]:.1f} mmol")
        plotar_resultados(df, titulo=f"Tanque {i}: Salvando {alvo}", ions_para_plotar=ions_plot)

    print("\n✓ Simulação concluída.")