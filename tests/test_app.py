import os

import pytest
from streamlit.testing.v1 import AppTest

from engine import nome_limpo
from locales import STRINGS
from presets import COMPOSITION_PRESETS

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app.py')


def abrir():
    at = AppTest.from_file(APP, default_timeout=120).run()
    assert not at.exception
    return at


def tela(at):
    ligados = {c.key[4:] for c in at.sidebar.checkbox if c.key.startswith('chk_') and c.value}
    conc = {n.key[5:]: n.value for n in at.sidebar.number_input if n.key and n.key.startswith('conc_')}
    return ligados, conc


@pytest.mark.parametrize('nome', list(COMPOSITION_PRESETS))
def test_preset_loads_full_composition(nome):
    at = abrir()
    at.selectbox(key='preset').select(nome).run()
    p = COMPOSITION_PRESETS[nome]
    ligados, conc = tela(at)
    assert ligados == set(p['quimica']) and conc == p['quimica']
    assert at.slider(key='ph').value == p['pH']
    assert at.number_input(key='temp').value == p['temp']


def test_switching_presets_back_and_forth():
    at = abrir()
    for nome in ('amd', 'lithium', 'amd'):
        at.selectbox(key='preset').select(nome).run()
        assert tela(at)[1] == COMPOSITION_PRESETS[nome]['quimica']


@pytest.mark.parametrize('lang', ['en', 'pt'])
def test_run_everything_and_change_price(lang):
    at = abrir()
    at.selectbox(key='lang').select(lang).run()
    at.selectbox(key='preset').select('amd').run()
    at.button[0].click().run()
    at.checkbox(key='run_opt').check().run()
    at.checkbox(key='run_sens').check().run()
    assert not at.exception and not at.error
    at.number_input(key='preco').set_value(0.9).run()
    assert not at.exception and at.success and not at.info   # resultado continua na tela


def test_cascade():
    at = abrir()
    at.checkbox(key='cascata').check().run()
    at.button[0].click().run()
    assert not at.exception and not at.error


def test_languages_have_the_same_keys():
    assert set(STRINGS['en']) == set(STRINGS['pt'])
    assert nome_limpo('Fe(3)') == 'Fe'
