"""
engine.py - Thermodynamic core of the Hydromet Simulator.

Titration with Smart Stop, cascade circuit and mass balance on top of PHREEQC.
Has no Streamlit dependency. Amounts are mmol per kg of feed water.

Conventions:
  - Protected metal: recovery = fraction that REMAINS dissolved.
  - Impurity: removal = fraction that PRECIPITATED.
  - Solids leave the system at every step (filter press), so they cannot redissolve.
"""

import os
import threading
import time
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from phreeqpython import PhreeqPython

_DB_DIR = Path(os.path.dirname(os.path.abspath(__file__))) / 'database'

# Muda sempre que um resultado numérico puder mudar (invalida pré-cálculos).
ENGINE_VERSION = '0.5.2'

PERDA_MAX_PADRAO = 0.01   # Smart Stop: para quando o alvo cai abaixo de 99% do inicial
PH_TETO_PADRAO = 12.0
LIMITE_REAGENTE_PADRAO = 5000.0
TEMPO_MAX_PADRAO_S = 60.0

# Motivos de parada
PARADA_SMART_STOP = 'smart_stop'
PARADA_SATURADO = 'alvo_saturado'
PARADA_PH = 'ph_teto'
PARADA_LIMITE = 'limite_reagente'
PARADA_TEMPO = 'tempo'

# =====================================================================
# CUSTOM PHASES
# Os log_k abaixo vêm da versão original do projeto e NÃO foram conferidos
# nas fontes (ver docs/VALIDATION.md).
# =====================================================================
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

# llnl.dat não tem Cu(OH)2 nem Y(OH)3.
_CUSTOM_PHASES_LLNL = """
PHASES
Cu(OH)2
    Cu(OH)2 = Cu+2 + 2OH-
    log_k -19.32
Y(OH)3
    Y(OH)3 = Y+3 + 3OH-
    log_k -23.2
END
"""

# phreeqc.dat com Fe e Al medidos em drenagem ácida sintética (pH 3 a 4,7):
# Mitchell & Wildeman (1996), doi:10.21000/JASMR96010681, log Ksp -38.9 +/- 0.3 (Fe)
# e -34.1 +/- 0.5 (Al). Aqui na forma M(OH)3 + 3H+ (soma 42). Sem entalpia: use perto
# da temperatura ambiente.
_PHASES_AMD = """
PHASES
Fe(OH)3_AMD
    Fe(OH)3 + 3H+ = Fe+3 + 3H2O
    log_k 3.1
Al(OH)3_AMD
    Al(OH)3 + 3H+ = Al+3 + 3H2O
    log_k 7.9
END
"""
_MINERAIS_AMD = {'Fe(3)': 'Fe(OH)3_AMD', 'Al': 'Al(OH)3_AMD'}

# Sólidos com sulfato, copiados do suplemento de Nordstrom (2020), doi:10.3390/min10060547.
# Entram junto com os hidróxidos do phreeqc.dat: forma-se o menos solúvel. Sem entalpia.
_PHASES_SULFATO = """
PHASES
Schwertmannite
    Fe8O8(SO4)1.26(OH)5.48 + 21.48H+ = 8Fe+3 + 1.26SO4-2 + 13.48H2O
    log_k 18.5
Basaluminite
    Al4(OH)10SO4 + 10H+ = 4Al+3 + SO4-2 + 10H2O
    log_k 24.0
END
"""
_MINERAIS_SULFATO = {'Fe(3)': 'Schwertmannite', 'Al': 'Basaluminite'}

# Passos menores no solver: com o padrão, o llnl.dat não converge com Fe alto.
_KNOBS = """
KNOBS
    -iterations 1000
    -step_size 10
    -pe_step_size 5
END
"""

DB_PHREEQC = 'phreeqc.dat'
DB_LLNL = 'llnl.dat'
DB_AMD = 'phreeqc.dat+AMD'
DB_SULFATO = 'phreeqc.dat+sulfate'
DB_LABELS = {
    DB_PHREEQC: 'PHREEQC (USGS)',
    DB_LLNL: 'LLNL (Lawrence Livermore)',
    DB_AMD: 'PHREEQC, AMD-calibrated Fe/Al',
    DB_SULFATO: 'PHREEQC + Fe/Al sulfate solids',
}

_pp_instances: dict = {}
# O PHREEQC não é seguro para uso simultâneo e a instância é compartilhada.
_LOCK = threading.RLock()


class MissingPhaseError(ValueError):
    """A mineral required by an active species is absent from the database."""


def get_phreeqc(database: str = DB_PHREEQC) -> PhreeqPython:
    """Return the shared PHREEQC instance, always naming the database explicitly.

    PhreeqPython() without arguments silently loads vitens.dat.
    """
    if database not in DB_LABELS:
        raise ValueError(f'Unsupported database: {database!r}')
    with _LOCK:
        if database not in _pp_instances:
            if database == DB_LLNL:
                pp = PhreeqPython(database=DB_LLNL, database_directory=_DB_DIR)
                pp.ip.run_string(_CUSTOM_PHASES_LLNL)
            else:
                pp = PhreeqPython(database=DB_PHREEQC)
                pp.ip.run_string(_CUSTOM_PHASES_PHREEQC)
                if database == DB_AMD:
                    pp.ip.run_string(_PHASES_AMD)
                elif database == DB_SULFATO:
                    pp.ip.run_string(_PHASES_SULFATO)
            pp.ip.run_string(_KNOBS)
            _pp_instances[database] = pp
        return _pp_instances[database]


# =====================================================================
# SPECIES REGISTRY - single source of truth
# =====================================================================
METAL_REGISTRY = {
    # ---- Metais base (já existiam na v0.1) ----
    'Fe(3)': {
        'label_pt': 'Ferro Férrico (Fe³⁺)',
        'label_en': 'Ferric Iron (Fe³⁺)',
        'label_curto': 'Fe',
        'mineral': 'Fe(OH)3(a)',
        'mineral_llnl': 'Fe(OH)3',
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
        'mineral_llnl': 'Gibbsite',     # llnl.dat não tem Al(OH)3 amorfo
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
        'mineral': 'Pyrochroite',       # Mn(OH)2: MnOOH exige um oxidante
        'mineral_llnl': 'Mn(OH)2(am)',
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
        'mineral_llnl': 'Zn(OH)2(epsilon)',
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
        'mineral_llnl': 'Y(OH)3',       # Fase customizada: não existe no llnl.dat
        'color': '#FBD38D',
        'default_mmol': 0.2,
        'ativo_padrao': False,
        'grupo': 'ree',
    },
}


def nome_limpo(chave_ion: str) -> str:
    """Strip the oxidation state: 'Fe(3)' -> 'Fe'."""
    return chave_ion.split('(')[0]


def obter_minerais(metais_ativos, database: str = DB_PHREEQC) -> list:
    """Return the mineral phases of the active species in the given database."""
    campo = 'mineral_llnl' if database == DB_LLNL else 'mineral'
    especiais = _MINERAIS_AMD if database == DB_AMD else {}
    fases = (especiais.get(c, METAL_REGISTRY[c][campo])
             for c in metais_ativos if c in METAL_REGISTRY)
    minerais = [f for f in fases if f]
    if database == DB_SULFATO and 'S(6)' in metais_ativos:
        minerais += [f for c, f in _MINERAIS_SULFATO.items() if c in metais_ativos]
    return minerais


def fases_ausentes(minerais, database: str = DB_PHREEQC) -> list:
    """Return the phases PHREEQC cannot find in the database."""
    ausentes = []
    with _LOCK:
        pp = get_phreeqc(database)
        for fase in minerais:
            sol = pp.add_solution({'pH': 7})
            try:
                sol.desaturate(fase)
            except Exception as erro:
                if 'Phase not found' not in str(erro):
                    raise
                ausentes.append(fase)
            finally:
                sol.forget()
    return ausentes


def ler_dissolvido(solucao, ions) -> dict:
    """Read total dissolved amounts (mmol), including every complex.

    total_element() is required: total() skips part of the complexes, such as
    HSO4- and Fe-OH species.
    """
    return {nome_limpo(i): solucao.total_element(nome_limpo(i)) for i in ions}


# =====================================================================
# TITRATION
# =====================================================================
@dataclass
class Titulacao:
    """Result of one tank.

    df holds one row per step. When the Smart Stop fires, the triggering step is
    the last row (Smart_Stop=True); the operating point is the row before it.
    """
    alvo: str
    df: pd.DataFrame
    motivo: str
    entrada: dict

    @property
    def operacao(self) -> pd.Series:
        """Last state at which the protected metal is still within the loss limit."""
        return self.df[~self.df['Smart_Stop']].iloc[-1]

    @property
    def naoh_mmol(self) -> float:
        return float(self.operacao['Reagente_Adicionado_mmol'])

    @property
    def ph(self) -> float:
        return float(self.operacao['pH'])

    @property
    def saida(self) -> dict:
        return {i: float(self.operacao[f'{i}_Dissolvido']) for i in self.entrada}


def _titular(agua, ions, titulante, minerais, alvo, incremento, perda_max,
             ph_teto, limite_reagente, tempo_max_s, refino):
    """Titrate `agua`. Returns (Titulacao, solution at the operating point)."""
    inicio = time.monotonic()
    alvo = nome_limpo(alvo)
    entrada = ler_dissolvido(agua, ions)
    if alvo not in entrada:
        raise ValueError(f'Protected species {alvo!r} is not in the feed.')
    minimo = entrada[alvo] * (1.0 - perda_max)

    def linha(sol, base, disparo=False):
        return {'Reagente_Adicionado_mmol': base, 'pH': sol.pH, 'Smart_Stop': disparo,
                **{f'{k}_Dissolvido': v for k, v in ler_dissolvido(sol, ions).items()}}

    def equilibrar(sol):
        if minerais:
            n = len(minerais)
            sol.equalize(list(minerais), [0] * n, [0] * n, [None] * n)

    # Passo 0: equilíbrio da alimentação, ainda sem base.
    atual = agua
    prox = atual.copy()
    equilibrar(prox)
    if prox.total_element(alvo) < minimo:
        linhas = [linha(atual, 0.0), linha(prox, 0.0, True)]
        prox.forget()
        return Titulacao(alvo, pd.DataFrame(linhas), PARADA_SATURADO, entrada), atual
    atual.forget()
    atual = prox
    linhas = [linha(atual, 0.0)]

    base, passo = 0.0, incremento
    passo_min = incremento / 25 if refino else incremento
    while True:
        if atual.pH >= ph_teto:
            motivo = PARADA_PH
            break
        if base + passo > limite_reagente:
            motivo = PARADA_LIMITE
            break
        if time.monotonic() - inicio >= tempo_max_s:
            motivo = PARADA_TEMPO
            break
        prox = atual.copy()
        prox.add(titulante, passo)
        equilibrar(prox)

        # SMART STOP - o alvo caiu abaixo do limite
        disparou = prox.total_element(alvo) < minimo
        passou_ph = prox.pH > ph_teto
        if (disparou or passou_ph) and passo > passo_min * 1.0001:
            prox.forget()           # refaz com passo menor
            passo /= 5
            continue
        if disparou:
            linhas.append(linha(prox, base + passo, True))
            prox.forget()
            motivo = PARADA_SMART_STOP
            break
        if passou_ph:
            prox.forget()
            motivo = PARADA_PH
            break
        base += passo
        atual.forget()
        atual = prox
        linhas.append(linha(atual, base))

    return Titulacao(alvo, pd.DataFrame(linhas), motivo, entrada), atual


def rodar_circuito_cascata(parametros_fisicos, quimica_inicial, titulante,
                           minerais_esperados, lista_alvos,
                           database: str = DB_PHREEQC, incremento=0.5,
                           limite_reagente=LIMITE_REAGENTE_PADRAO,
                           perda_max=PERDA_MAX_PADRAO, ph_teto=PH_TETO_PADRAO,
                           tempo_max_s=TEMPO_MAX_PADRAO_S, refino=True) -> list:
    """Run tanks in series. The filtrate of each tank feeds the next.

    The PHREEQC solution itself is carried forward, so sodium, charge and every
    element are conserved between tanks.

    Args:
        perda_max: loss of the protected metal that fires the Smart Stop (0.01 = 1%).
        ph_teto: pH at which dosing stops.
        tempo_max_s: time limit of each tank.
        refino: shrink the step near the stopping point.

    Returns:
        list of Titulacao, one per tank.
    """
    with _LOCK:
        pp = get_phreeqc(database)
        ausentes = fases_ausentes(minerais_esperados, database)
        if ausentes:
            raise MissingPhaseError(
                f"Phases not found in {database}: {', '.join(ausentes)}")
        tanques = []
        try:
            agua = pp.add_solution({
                'pH': parametros_fisicos['pH'],
                'temp': parametros_fisicos.get('temperature', 25.0),
                **quimica_inicial,
            })
            for alvo in lista_alvos:
                r, agua = _titular(
                    agua, list(quimica_inicial), titulante, minerais_esperados, alvo,
                    incremento, perda_max, ph_teto, limite_reagente, tempo_max_s, refino)
                tanques.append(r)
        finally:
            numeros = list(pp.ip.get_solution_list())
            if numeros:             # nada fica preso na memória
                pp.remove_solutions(numeros)
        return tanques


def motor_titulacao_universal(parametros_agua, ions_dissolvidos, titulante,
                              minerais_esperados, produto_alvo, **opcoes) -> Titulacao:
    """Titrate a single tank. Options are those of rodar_circuito_cascata."""
    return rodar_circuito_cascata(parametros_agua, ions_dissolvidos, titulante,
                                  minerais_esperados, [produto_alvo], **opcoes)[0]


# =====================================================================
# MASS BALANCE
# =====================================================================
def calcular_balanco_massa(tanques: list) -> pd.DataFrame:
    """Per-stage balance. Negative precipitation is NOT hidden: it signals an error."""
    linhas = []
    for i, r in enumerate(tanques, start=1):
        saida = r.saida
        for ion, ent in r.entrada.items():
            rem = (ent - saida[ion]) / ent * 100 if ent > 0 else 0.0
            linhas.append({
                'Estágio': f'T{i} ({r.alvo})', 'Íon': ion,
                'Papel': 'protegido' if ion == r.alvo else 'impureza' if ion != 'S' else 'ânion',
                'Entrada (mmol)': ent, 'Saída (mmol)': saida[ion],
                'Precipitado (mmol)': ent - saida[ion],
                'Remoção (%)': rem, 'Recuperação (%)': 100 - rem,
            })
    return pd.DataFrame(linhas)


def calcular_balanco_global(tanques: list) -> pd.DataFrame:
    """Feed of the first tank versus filtrate of the last one."""
    linhas = []
    for ion, ent in tanques[0].entrada.items():
        sai = tanques[-1].saida[ion]
        prec = sum(r.entrada[ion] - r.saida[ion] for r in tanques)
        rem = (ent - sai) / ent * 100 if ent > 0 else 0.0
        linhas.append({
            'Íon': ion, 'Entrada (mmol)': ent, 'Saída (mmol)': sai,
            'Precipitado (mmol)': prec, 'Erro de fechamento (mmol)': ent - sai - prec,
            'Remoção (%)': rem, 'Recuperação (%)': 100 - rem,
        })
    return pd.DataFrame(linhas)


# =====================================================================
# SHARED METRICS
# =====================================================================
def remocao_impurezas(entrada: dict, saida: dict, alvo: str) -> float:
    """Molar removal (%) of all cations except the protected one."""
    imp = [i for i in entrada if i not in (nome_limpo(alvo), 'S')]
    total = sum(entrada[i] for i in imp)
    if total <= 0:
        return 0.0
    return 100 * (total - sum(saida[i] for i in imp)) / total


def perda_alvo(entrada: dict, saida: dict, alvo: str) -> float:
    """Loss (%) of the protected metal."""
    a = nome_limpo(alvo)
    return 100 * (entrada[a] - saida[a]) / entrada[a]
