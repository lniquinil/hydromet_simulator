import pytest

import engine as e
from presets import COMPOSITION_PRESETS

DBS = list(e.DB_LABELS)
COM_MINERAL = [k for k, i in e.METAL_REGISTRY.items() if i['mineral']]
FEED = {'Fe(3)': 10.0, 'Al': 5.0, 'Mg': 3.0, 'S(6)': 50.0}
P = {'pH': 2.0, 'temperature': 25.0}


def run(db, q=FEED, alvo='Al', **kw):
    return e.motor_titulacao_universal(
        P, q, 'NaOH', e.obter_minerais(q, db), alvo, database=db, **kw)


def test_default_database_is_phreeqc_dat(monkeypatch):
    chamadas = []
    original = e.PhreeqPython
    monkeypatch.setattr(e, 'PhreeqPython', lambda **k: chamadas.append(k) or original(**k))
    monkeypatch.setattr(e, '_pp_instances', {})
    e.get_phreeqc()
    assert chamadas == [{'database': 'phreeqc.dat'}]


@pytest.mark.parametrize('db', DBS)
@pytest.mark.parametrize('chave', COM_MINERAL)
def test_mineral_exists(db, chave):
    assert e.fases_ausentes(e.obter_minerais([chave], db), db) == []


def test_missing_phase_raises():
    with pytest.raises(e.MissingPhaseError):
        e.motor_titulacao_universal(P, FEED, 'NaOH', ['NoSuchPhase'], 'Al')


@pytest.mark.parametrize('db', DBS)
@pytest.mark.parametrize('ph', [2.0, 4.0])
@pytest.mark.parametrize('chave', list(e.METAL_REGISTRY))
def test_feed_reading_equals_input(db, ph, chave):
    q = {chave: 2.0, 'S(6)': 50.0}
    with e._LOCK:
        s = e.get_phreeqc(db).add_solution({'pH': ph, 'temp': 25, **q})
        lido = e.ler_dissolvido(s, q)
        s.forget()
    for k, v in q.items():
        assert lido[e.nome_limpo(k)] == pytest.approx(v, rel=1e-4)


@pytest.mark.parametrize('db', DBS)
@pytest.mark.parametrize('chave', COM_MINERAL)
def test_dissolved_plus_solid_equals_feed(db, chave):
    """The solid is counted by PHREEQC itself, independently of our subtraction."""
    fase = e.obter_minerais([chave], db)[0]
    q = {chave: 20.0, 'S(6)': 50.0}
    with e._LOCK:
        pp = e.get_phreeqc(db)
        s = pp.add_solution({'pH': 2.0, 'temp': 25, **q})
        s.add('NaOH', 100)
        solido = pp.add_equilibrium_phase([fase], [0], [0])
        s.interact(solido)
        dissolvido = s.total_element(e.nome_limpo(chave))
        solido_mmol = solido.components[fase] * 1000
        s.forget()
    assert solido_mmol > 1
    assert dissolvido + solido_mmol == pytest.approx(20.0, rel=1e-3)


@pytest.mark.parametrize('db', DBS)
def test_cascade_conserves_mass(db):
    tanques = e.rodar_circuito_cascata(
        P, FEED, 'NaOH', e.obter_minerais(FEED, db), ['Al', 'Mg'], database=db)
    for ion, v in FEED.items():
        assert tanques[0].entrada[e.nome_limpo(ion)] == pytest.approx(v, rel=1e-4)
    for ion in tanques[0].saida:
        assert tanques[1].entrada[ion] == pytest.approx(tanques[0].saida[ion], rel=1e-6, abs=1e-9)
    g = e.calcular_balanco_global(tanques).set_index('Íon')
    assert g['Erro de fechamento (mmol)'].abs().max() < 1e-6
    assert (g['Precipitado (mmol)'] > -1e-6).all()
    if db != e.DB_SULFATO:
        assert g.loc['S', 'Precipitado (mmol)'] == pytest.approx(0, abs=1e-3)


@pytest.mark.parametrize('db', DBS)
def test_smart_stop_known_case(db):
    r = run(db)
    assert r.motivo == e.PARADA_SMART_STOP
    ultima = r.df.iloc[-1]
    assert ultima['Smart_Stop'] and r.df['Smart_Stop'].sum() == 1
    assert ultima['Al_Dissolvido'] < 0.99 * r.entrada['Al'] <= r.saida['Al']
    assert r.saida['Fe'] < 0.05 * r.entrada['Fe']      # o Fe sai antes do Al
    assert 3.0 < r.ph < 5.5
    assert ultima['Reagente_Adicionado_mmol'] - r.naoh_mmol <= 0.5 / 25 + 1e-9


@pytest.mark.parametrize('db', DBS)
@pytest.mark.parametrize('chave', [k for k in COM_MINERAL if k != 'Ca'])
def test_smart_stop_fires_for_every_hydroxide(db, chave):
    r = run(db, {chave: 2.0, 'S(6)': 20.0}, e.nome_limpo(chave))
    assert r.motivo == e.PARADA_SMART_STOP


def test_other_stops_are_reported():
    r = run(e.DB_PHREEQC, perda_max=1.0, ph_teto=3.0)
    assert r.motivo == e.PARADA_PH and 2.8 < r.ph <= 3.0
    assert run(e.DB_PHREEQC, limite_reagente=2).motivo == e.PARADA_LIMITE
    assert run(e.DB_PHREEQC, tempo_max_s=0).motivo == e.PARADA_TEMPO


def test_saturated_inlet_is_reported():
    r = run(e.DB_PHREEQC, {'Ca': 15.0, 'Al': 5.0, 'S(6)': 50.0}, 'Ca')
    assert r.motivo == e.PARADA_SATURADO and r.naoh_mmol == 0


def test_solutions_are_released():
    run(e.DB_PHREEQC)
    assert len(e.get_phreeqc(e.DB_PHREEQC).ip.get_solution_list()) == 0


def test_preset_species_exist():
    for p in COMPOSITION_PRESETS.values():
        assert set(p['quimica']) <= set(e.METAL_REGISTRY)


def test_amd_option_precipitates_earlier_and_leaves_phreeqc_alone():
    q = {'Fe(3)': 10.0, 'Al': 5.0, 'S(6)': 50.0}
    assert e.obter_minerais(q, e.DB_PHREEQC) == ['Fe(OH)3(a)', 'Al(OH)3(a)']
    assert e.obter_minerais(q, e.DB_AMD) == ['Fe(OH)3_AMD', 'Al(OH)3_AMD']
    assert e.fases_ausentes(['Fe(OH)3_AMD'], e.DB_PHREEQC) == ['Fe(OH)3_AMD']
    assert run(e.DB_AMD, q, 'Al').ph < run(e.DB_PHREEQC, q, 'Al').ph


@pytest.mark.parametrize('chave, fase, metal_por_s', [
    ('Al', 'Basaluminite', 4.0), ('Fe(3)', 'Schwertmannite', 8 / 1.26)])
def test_sulfate_solid_removes_metal_and_sulfate_in_its_formula_ratio(chave, fase, metal_por_s):
    q = {chave: 10.0, 'S(6)': 50.0}
    r = e.motor_titulacao_universal(
        P, q, 'NaOH', [fase], chave, database=e.DB_SULFATO, perda_max=0.5)
    ion = e.nome_limpo(chave)
    metal, s = r.entrada[ion] - r.saida[ion], r.entrada['S'] - r.saida['S']
    assert metal > 1 and metal / s == pytest.approx(metal_por_s, rel=1e-3)


def test_sulfate_option_needs_sulfate():
    assert 'Basaluminite' in e.obter_minerais(['Al', 'S(6)'], e.DB_SULFATO)
    assert e.obter_minerais(['Al'], e.DB_SULFATO) == ['Al(OH)3(a)']
