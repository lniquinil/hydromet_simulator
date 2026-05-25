"""
engine.py — Motor termodinâmico do Hydromet Simulator.

Centraliza toda a lógica de simulação (titulação, cascata, balanço de massa)
usando PHREEQC via phreeqpython. Módulo consumido por app.py (Streamlit) e
simulacao_base.py (CLI).
"""

import pandas as pd
from phreeqpython import PhreeqPython

# =====================================================================
# FASES CUSTOMIZADAS — minerais ausentes no phreeqc.dat padrão
# =====================================================================
# O banco phreeqc.dat não inclui Brucite (Mg(OH)2) nem Cu(OH)2.
# Definimos essas fases via PHREEQC input string com log_k da literatura.
_CUSTOM_PHASES = """
PHASES
Brucite
    Mg(OH)2 = Mg+2 + 2OH-
    log_k = -11.16
Cu(OH)2
    Cu(OH)2 = Cu+2 + 2OH-
    log_k = -19.32
END
"""

# =====================================================================
# SINGLETON — garante uma única instância do motor PHREEQC por processo
# =====================================================================
_pp_instance = None


def get_phreeqc():
    """Retorna (e cria se necessário) a instância singleton do PhreeqPython.

    Injeta fases customizadas (Brucite, Cu(OH)2) que não existem no
    banco de dados padrão phreeqc.dat.
    """
    global _pp_instance
    if _pp_instance is None:
        _pp_instance = PhreeqPython()
        # Injeta as fases que faltam no banco padrão
        _pp_instance.ip.run_string(_CUSTOM_PHASES)
    return _pp_instance


# =====================================================================
# REGISTRO DE METAIS — fonte única de verdade para espécies configuráveis
# =====================================================================
METAL_REGISTRY = {
    # ---- Metais base (já existiam na v0.1) ----
    'Fe(3)': {
        'label_pt': 'Ferro Férrico (Fe³⁺)',
        'label_en': 'Ferric Iron (Fe³⁺)',
        'label_curto': 'Fe',
        'mineral': 'Fe(OH)3(a)',
        'color': '#E53E3E',
        'default_mmol': 10.0,
        'ativo_padrao': True,
    },
    'Al': {
        'label_pt': 'Alumínio (Al³⁺)',
        'label_en': 'Aluminium (Al³⁺)',
        'label_curto': 'Al',
        'mineral': 'Al(OH)3(a)',
        'color': '#ED8936',
        'default_mmol': 5.0,
        'ativo_padrao': True,
    },
    'Ca': {
        'label_pt': 'Cálcio (Ca²⁺)',
        'label_en': 'Calcium (Ca²⁺)',
        'label_curto': 'Ca',
        'mineral': 'Gypsum',
        'color': '#4299E1',
        'default_mmol': 15.0,
        'ativo_padrao': True,
    },
    'Mg': {
        'label_pt': 'Magnésio (Mg²⁺)',
        'label_en': 'Magnesium (Mg²⁺)',
        'label_curto': 'Mg',
        'mineral': 'Brucite',       # Fase customizada (injetada via _CUSTOM_PHASES)
        'color': '#48BB78',
        'default_mmol': 3.0,
        'ativo_padrao': False,
    },
    # ---- Metais novos (v0.2) ----
    'Mn(2)': {
        'label_pt': 'Manganês (Mn²⁺)',
        'label_en': 'Manganese (Mn²⁺)',
        'label_curto': 'Mn',
        'mineral': 'Manganite',     # MnOOH — presente no phreeqc.dat
        'color': '#9F7AEA',
        'default_mmol': 2.0,
        'ativo_padrao': False,
    },
    'Zn': {
        'label_pt': 'Zinco (Zn²⁺)',
        'label_en': 'Zinc (Zn²⁺)',
        'label_curto': 'Zn',
        'mineral': 'Zn(OH)2(e)',    # Presente no phreeqc.dat
        'color': '#38B2AC',
        'default_mmol': 2.0,
        'ativo_padrao': False,
    },
    'Cu(2)': {
        'label_pt': 'Cobre (Cu²⁺)',
        'label_en': 'Copper (Cu²⁺)',
        'label_curto': 'Cu',
        'mineral': 'Cu(OH)2',       # Fase customizada (injetada via _CUSTOM_PHASES)
        'color': '#F56565',
        'default_mmol': 1.0,
        'ativo_padrao': False,
    },
    # NOTA: Ni removido — phreeqc.dat não possui espécies mestras para Níquel.
    # ---- Ânion ----
    'S(6)': {
        'label_pt': 'Sulfato (SO₄²⁻)',
        'label_en': 'Sulfate (SO₄²⁻)',
        'label_curto': 'S',
        'mineral': None,       # Sulfato não precipita diretamente como hidróxido
        'color': '#A0AEC0',
        'default_mmol': 50.0,
        'ativo_padrao': True,
    },
}


def obter_minerais(metais_ativos):
    """Deriva a lista de minerais esperados a partir dos metais selecionados.

    Args:
        metais_ativos: lista de chaves do METAL_REGISTRY (ex: ['Fe(3)', 'Al'])

    Returns:
        Lista de nomes de fases minerais para desaturação.
    """
    minerais = []
    for chave in metais_ativos:
        info = METAL_REGISTRY.get(chave)
        if info and info['mineral'] is not None:
            minerais.append(info['mineral'])
    return minerais


def obter_cores(metais_ativos):
    """Retorna dicionário {label_curto: cor} para os metais ativos."""
    cores = {}
    for chave in metais_ativos:
        info = METAL_REGISTRY.get(chave)
        if info:
            cores[info['label_curto']] = info['color']
    return cores


def nome_limpo(chave_ion):
    """Extrai o nome base do íon: 'Fe(3)' -> 'Fe', 'Mn(2)' -> 'Mn'."""
    return chave_ion.split('(')[0]


# =====================================================================
# MOTOR DE TITULAÇÃO — simula adição incremental de base
# =====================================================================
def motor_titulacao_universal(parametros_agua, ions_dissolvidos, titulante,
                              minerais_esperados, produto_alvo,
                              incremento=0.5, limite_reagente=5000):
    """Titula a solução com base incremental até o Smart Stop ser acionado.

    O Smart Stop para a adição de base quando a concentração do produto_alvo
    cai mais de 1% em relação ao valor inicial (início de co-precipitação).

    Args:
        parametros_agua: dict com 'pH' e 'temperature'
        ions_dissolvidos: dict {chave_PHREEQC: concentração_mmol}
        titulante: str, nome do reagente (ex: 'NaOH')
        minerais_esperados: list de fases minerais para desaturar
        produto_alvo: str, chave base do metal a preservar (ex: 'Al')
        incremento: float, mmol de base adicionados por passo
        limite_reagente: float, limite máximo de base (safety)

    Returns:
        pd.DataFrame com colunas: Reagente_Adicionado_mmol, pH, <Ion>_Dissolvido...
    """
    pp = get_phreeqc()

    solucao = parametros_agua.copy()
    solucao.update(ions_dissolvidos)
    agua = pp.add_solution(solucao)

    resultados = []
    base_adicionada = 0.0
    concentracao_inicial_alvo = agua.total(produto_alvo)

    while True:
        # Registra estado atual
        estado_atual = {
            'Reagente_Adicionado_mmol': base_adicionada,
            'pH': agua.pH,
        }
        for ion in ions_dissolvidos.keys():
            nc = nome_limpo(ion)
            estado_atual[f'{nc}_Dissolvido'] = agua.total(nc)

        resultados.append(estado_atual)

        # Adiciona incremento de base
        agua.add(titulante, incremento)
        base_adicionada += incremento

        # Força precipitação de fases supersaturadas (simula filtro-prensa)
        for mineral in minerais_esperados:
            try:
                agua.desaturate(mineral)
            except Exception:
                # Mineral não disponível no banco de dados — ignora silenciosamente
                pass

        # SMART STOP — para antes de co-precipitar o produto alvo
        concentracao_atual_alvo = agua.total(produto_alvo)
        if concentracao_atual_alvo < (concentracao_inicial_alvo * 0.99):
            break

        if base_adicionada > limite_reagente:
            break

    return pd.DataFrame(resultados)


# =====================================================================
# CIRCUITO EM CASCATA — múltiplos tanques em série
# =====================================================================
def rodar_circuito_cascata(parametros_fisicos, quimica_inicial, titulante,
                           minerais_esperados, lista_alvos):
    """Simula tanques em série com filtro-prensa entre estágios.

    O transbordo (fração dissolvida) de um tanque alimenta o próximo.

    Args:
        parametros_fisicos: dict com 'pH' e 'temperature'
        quimica_inicial: dict {chave_PHREEQC: concentração_mmol}
        titulante: str, nome do reagente
        minerais_esperados: list de fases minerais
        lista_alvos: list de str — metal a preservar em cada estágio

    Returns:
        Lista de tuplas (nome_alvo, pd.DataFrame) — uma por tanque.
    """
    resultados_tanques = []
    agua_atual = quimica_inicial.copy()
    ph_atual = parametros_fisicos['pH']

    for alvo in lista_alvos:
        fisico_atual = {
            'pH': ph_atual,
            'temperature': parametros_fisicos.get('temperature', 25.0),
        }

        df_tanque = motor_titulacao_universal(
            fisico_atual, agua_atual, titulante, minerais_esperados, alvo
        )
        resultados_tanques.append((alvo, df_tanque))

        # --- Simulação do filtro-prensa ---
        ultima_linha = df_tanque.iloc[-1]
        ph_atual = ultima_linha['pH']

        nova_quimica = {}
        for ion in agua_atual.keys():
            coluna = f"{nome_limpo(ion)}_Dissolvido"
            if coluna in ultima_linha:
                nova_quimica[ion] = ultima_linha[coluna]
        agua_atual = nova_quimica

    return resultados_tanques


# =====================================================================
# BALANÇO DE MASSA — resumo input vs output por estágio
# =====================================================================
def calcular_balanco_massa(quimica_inicial, resultados_tanques):
    """Calcula balanço de massa: entrada, saída dissolvida e precipitado por estágio.

    Args:
        quimica_inicial: dict original {chave_PHREEQC: mmol}
        resultados_tanques: lista de tuplas (alvo, df) retornada pela cascata

    Returns:
        pd.DataFrame com colunas: Estágio, Íon, Entrada_mmol, Saída_mmol, Precipitado_mmol, Remoção_%
    """
    linhas = []
    entrada_atual = {nome_limpo(k): v for k, v in quimica_inicial.items()}

    for i, (alvo, df) in enumerate(resultados_tanques, start=1):
        ultima = df.iloc[-1]

        for ion_base, entrada_mmol in entrada_atual.items():
            col_dissolvido = f'{ion_base}_Dissolvido'
            if col_dissolvido in ultima:
                saida_mmol = ultima[col_dissolvido]
            else:
                saida_mmol = entrada_mmol  # sem dados → assume passagem total

            precipitado = max(0.0, entrada_mmol - saida_mmol)
            remocao_pct = (precipitado / entrada_mmol * 100) if entrada_mmol > 0 else 0.0

            linhas.append({
                'Estágio': f'Tanque {i} (salvar {alvo})',
                'Íon': ion_base,
                'Entrada (mmol)': round(entrada_mmol, 4),
                'Saída (mmol)': round(saida_mmol, 4),
                'Precipitado (mmol)': round(precipitado, 4),
                'Remoção (%)': round(remocao_pct, 2),
            })

        # Atualiza entrada para o próximo estágio
        entrada_atual = {}
        for ion_base in [nome_limpo(k) for k in quimica_inicial.keys()]:
            col_dissolvido = f'{ion_base}_Dissolvido'
            if col_dissolvido in ultima:
                entrada_atual[ion_base] = ultima[col_dissolvido]

    return pd.DataFrame(linhas)
