"""
engine.py — Motor termodinâmico do Hydromet Simulator.

Centraliza toda a lógica de simulação (titulação, cascata, balanço de massa)
usando PHREEQC via phreeqpython. Módulo consumido por app.py (Streamlit) e
simulacao_base.py (CLI).

Bancos de dados suportados:
  - 'phreeqc.dat' (padrão USGS): todos os metais via fases customizadas + REE
  - 'llnl.dat' (Lawrence Livermore): cobertura nativa de REE, menor necessidade
    de fases customizadas.
"""

import os
import pandas as pd
from phreeqpython import PhreeqPython

# Diretório base do projeto (onde engine.py reside)
_PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
_DB_DIR = os.path.join(_PROJECT_DIR, 'database')

# =====================================================================
# FASES CUSTOMIZADAS — por banco de dados
# =====================================================================

# phreeqc.dat: injeta Brucite, Cu(OH)2 e todos os hidróxidos de REE
# (nenhum desses existe no banco padrão)
# phreeqc.dat não contém espécies mestras para REE — precisamos definir
# SOLUTION_MASTER_SPECIES, SOLUTION_SPECIES e PHASES para cada elemento.
# Pesos atômicos (IUPAC 2021), log_k de hidrólise: Wood (1990) / Sholkovitz (1992)
_CUSTOM_PHASES_PHREEQC = """
SOLUTION_MASTER_SPECIES
# Element  Species    Alk    gfw       Element_gfw
  La       La+3       0.0    138.905   138.905
  Ce       Ce+3       0.0    140.116   140.116
  Pr       Pr+3       0.0    140.908   140.908
  Nd       Nd+3       0.0    144.242   144.242
  Sm       Sm+3       0.0    150.360   150.360
  Y        Y+3        0.0    88.906    88.906

SOLUTION_SPECIES
# --- Lantânio (La) ---
La+3 = La+3
    log_k 0.0
La+3 + H2O = LaOH+2 + H+
    log_k -8.5

# --- Cério III (Ce) ---
Ce+3 = Ce+3
    log_k 0.0
Ce+3 + H2O = CeOH+2 + H+
    log_k -8.3

# --- Praseodímio (Pr) ---
Pr+3 = Pr+3
    log_k 0.0
Pr+3 + H2O = PrOH+2 + H+
    log_k -8.2

# --- Neodímio (Nd) ---
Nd+3 = Nd+3
    log_k 0.0
Nd+3 + H2O = NdOH+2 + H+
    log_k -8.0

# --- Samário (Sm) ---
Sm+3 = Sm+3
    log_k 0.0
Sm+3 + H2O = SmOH+2 + H+
    log_k -7.9

# --- Ítrio (Y) ---
Y+3 = Y+3
    log_k 0.0
Y+3 + H2O = YOH+2 + H+
    log_k -7.7

PHASES
Brucite
    Mg(OH)2 = Mg+2 + 2OH-
    log_k -11.16
Cu(OH)2
    Cu(OH)2 = Cu+2 + 2OH-
    log_k -19.32
La(OH)3
    La(OH)3 = La+3 + 3OH-
    log_k -18.7
Ce(OH)3
    Ce(OH)3 = Ce+3 + 3OH-
    log_k -19.8
Pr(OH)3
    Pr(OH)3 = Pr+3 + 3OH-
    log_k -20.5
Nd(OH)3
    Nd(OH)3 = Nd+3 + 3OH-
    log_k -21.0
Sm(OH)3
    Sm(OH)3 = Sm+3 + 3OH-
    log_k -21.4
Y(OH)3
    Y(OH)3 = Y+3 + 3OH-
    log_k -23.2
END
"""

# llnl.dat: já contém Brucite e hidróxidos de REE nativamente.
# Injetamos apenas Cu(OH)2, que não está presente.
_CUSTOM_PHASES_LLNL = """
PHASES
Cu(OH)2
    Cu(OH)2 = Cu+2 + 2OH-
    log_k -19.32
END
"""

# =====================================================================
# SINGLETON — uma instância por banco de dados
# =====================================================================
_pp_instances: dict = {}  # {database_name: PhreeqPython instance}

DB_PHREEQC = 'phreeqc.dat'
DB_LLNL = 'llnl.dat'
DB_LABELS = {
    DB_PHREEQC: 'PHREEQC (USGS)',
    DB_LLNL: 'LLNL (Lawrence Livermore)',
}


def get_phreeqc(database: str = DB_PHREEQC) -> PhreeqPython:
    """Retorna (e cria se necessário) a instância do PhreeqPython para o banco.

    Cada banco de dados tem sua própria instância singleton. A troca de banco
    em runtime é suportada — a nova instância é criada sob demanda.

    Args:
        database: 'phreeqc.dat' (padrão USGS) ou 'llnl.dat' (LLNL).

    Returns:
        Instância PhreeqPython pronta para uso.
    """
    global _pp_instances
    if database not in _pp_instances:
        if database == DB_LLNL:
            llnl_path = os.path.join(_DB_DIR, 'llnl.dat')
            pp = PhreeqPython(database=llnl_path)
            pp.ip.run_string(_CUSTOM_PHASES_LLNL)
        else:
            pp = PhreeqPython()  # phreeqc.dat padrão
            pp.ip.run_string(_CUSTOM_PHASES_PHREEQC)
        _pp_instances[database] = pp
    return _pp_instances[database]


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
        'mineral_llnl': 'Fe(OH)3(a)',   # mesmo nome no llnl.dat
        'color': '#E53E3E',
        'default_mmol': 10.0,
        'ativo_padrao': True,
        'grupo': 'base',
    },
    'Al': {
        'label_pt': 'Alumínio (Al³⁺)',
        'label_en': 'Aluminium (Al³⁺)',
        'label_curto': 'Al',
        'mineral': 'Al(OH)3(a)',
        'mineral_llnl': 'Al(OH)3(a)',
        'color': '#ED8936',
        'default_mmol': 5.0,
        'ativo_padrao': True,
        'grupo': 'base',
    },
    'Ca': {
        'label_pt': 'Cálcio (Ca²⁺)',
        'label_en': 'Calcium (Ca²⁺)',
        'label_curto': 'Ca',
        'mineral': 'Gypsum',
        'mineral_llnl': 'Gypsum',
        'color': '#4299E1',
        'default_mmol': 15.0,
        'ativo_padrao': True,
        'grupo': 'base',
    },
    'Mg': {
        'label_pt': 'Magnésio (Mg²⁺)',
        'label_en': 'Magnesium (Mg²⁺)',
        'label_curto': 'Mg',
        'mineral': 'Brucite',           # Fase customizada no phreeqc.dat
        'mineral_llnl': 'Brucite',      # Nativo no llnl.dat
        'color': '#48BB78',
        'default_mmol': 3.0,
        'ativo_padrao': False,
        'grupo': 'base',
    },
    # ---- Metais novos (v0.2) ----
    'Mn(2)': {
        'label_pt': 'Manganês (Mn²⁺)',
        'label_en': 'Manganese (Mn²⁺)',
        'label_curto': 'Mn',
        'mineral': 'Manganite',         # MnOOH — presente no phreeqc.dat
        'mineral_llnl': 'Manganite',
        'color': '#9F7AEA',
        'default_mmol': 2.0,
        'ativo_padrao': False,
        'grupo': 'base',
    },
    'Zn': {
        'label_pt': 'Zinco (Zn²⁺)',
        'label_en': 'Zinc (Zn²⁺)',
        'label_curto': 'Zn',
        'mineral': 'Zn(OH)2(e)',        # Presente no phreeqc.dat
        'mineral_llnl': 'Zn(OH)2(e)',
        'color': '#38B2AC',
        'default_mmol': 2.0,
        'ativo_padrao': False,
        'grupo': 'base',
    },
    'Cu(2)': {
        'label_pt': 'Cobre (Cu²⁺)',
        'label_en': 'Copper (Cu²⁺)',
        'label_curto': 'Cu',
        'mineral': 'Cu(OH)2',           # Fase customizada (ambos os bancos)
        'mineral_llnl': 'Cu(OH)2',
        'color': '#F56565',
        'default_mmol': 1.0,
        'ativo_padrao': False,
        'grupo': 'base',
    },
    # NOTA: Ni removido — phreeqc.dat não possui espécies mestras para Níquel.
    # ---- Ânion ----
    'S(6)': {
        'label_pt': 'Sulfato (SO₄²⁻)',
        'label_en': 'Sulfate (SO₄²⁻)',
        'label_curto': 'S',
        'mineral': None,
        'mineral_llnl': None,
        'color': '#A0AEC0',
        'default_mmol': 50.0,
        'ativo_padrao': True,
        'grupo': 'base',
    },
    # =====================================================================
    # TERRAS RARAS / REE (v0.2 — adicionado com toggle de banco de dados)
    # =====================================================================
    # Precipitam como hidróxidos trivalentes (pH 6–8), após Fe³⁺ e Al³⁺.
    # Ordem de precipitação (contração lantanídica): Sm < Nd < Pr < Ce < La
    #
    # log_k para phreeqc.dat: fases customizadas injetadas via _CUSTOM_PHASES_PHREEQC
    # log_k para llnl.dat: fases nativas do banco (La(OH)3, Ce(OH)3, etc.)
    # Fontes: Wood (1990), Sholkovitz (1992), NIST-46 (Martell & Smith)
    # =====================================================================
    'La': {
        'label_pt': 'Lantânio (La³⁺)',
        'label_en': 'Lanthanum (La³⁺)',
        'label_curto': 'La',
        'mineral': 'La(OH)3',           # Fase customizada no phreeqc.dat
        'mineral_llnl': 'La(OH)3',      # Nativo no llnl.dat
        'color': '#B794F4',
        'default_mmol': 0.5,
        'ativo_padrao': False,
        'grupo': 'ree',
    },
    'Ce': {
        'label_pt': 'Cério (Ce³⁺)',
        'label_en': 'Cerium (Ce³⁺)',
        'label_curto': 'Ce',
        'mineral': 'Ce(OH)3',
        'mineral_llnl': 'Ce(OH)3',
        'color': '#76E4F7',
        'default_mmol': 0.5,
        'ativo_padrao': False,
        'grupo': 'ree',
    },
    'Pr': {
        'label_pt': 'Praseodímio (Pr³⁺)',
        'label_en': 'Praseodymium (Pr³⁺)',
        'label_curto': 'Pr',
        'mineral': 'Pr(OH)3',
        'mineral_llnl': 'Pr(OH)3',
        'color': '#68D391',
        'default_mmol': 0.3,
        'ativo_padrao': False,
        'grupo': 'ree',
    },
    'Nd': {
        'label_pt': 'Neodímio (Nd³⁺)',
        'label_en': 'Neodymium (Nd³⁺)',
        'label_curto': 'Nd',
        'mineral': 'Nd(OH)3',
        'mineral_llnl': 'Nd(OH)3',
        'color': '#F6E05E',
        'default_mmol': 0.3,
        'ativo_padrao': False,
        'grupo': 'ree',
    },
    'Sm': {
        'label_pt': 'Samário (Sm³⁺)',
        'label_en': 'Samarium (Sm³⁺)',
        'label_curto': 'Sm',
        'mineral': 'Sm(OH)3',
        'mineral_llnl': 'Sm(OH)3',
        'color': '#FC8181',
        'default_mmol': 0.1,
        'ativo_padrao': False,
        'grupo': 'ree',
    },
    'Y': {
        'label_pt': 'Ítrio (Y³⁺)',
        'label_en': 'Yttrium (Y³⁺)',
        'label_curto': 'Y',
        'mineral': 'Y(OH)3',
        'mineral_llnl': 'Y(OH)3',
        'color': '#FBD38D',
        'default_mmol': 0.2,
        'ativo_padrao': False,
        'grupo': 'ree',
    },
}


def obter_minerais(metais_ativos, database: str = DB_PHREEQC):
    """Deriva a lista de minerais esperados a partir dos metais selecionados.

    Usa 'mineral_llnl' quando o banco llnl.dat está ativo, pois alguns
    nomes de fases diferem entre os bancos.

    Args:
        metais_ativos: lista de chaves do METAL_REGISTRY (ex: ['Fe(3)', 'Al'])
        database: banco de dados ativo ('phreeqc.dat' ou 'llnl.dat')

    Returns:
        Lista de nomes de fases minerais para desaturação.
    """
    campo_mineral = 'mineral_llnl' if database == DB_LLNL else 'mineral'
    minerais = []
    for chave in metais_ativos:
        info = METAL_REGISTRY.get(chave)
        if info:
            fase = info.get(campo_mineral) or info.get('mineral')
            if fase is not None:
                minerais.append(fase)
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
                              incremento=0.5, limite_reagente=5000,
                              database: str = DB_PHREEQC):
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
    pp = get_phreeqc(database)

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
                           minerais_esperados, lista_alvos,
                           database: str = DB_PHREEQC):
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
            fisico_atual, agua_atual, titulante, minerais_esperados, alvo,
            database=database,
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
