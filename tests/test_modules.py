import io

import pandas as pd
import pytest

import engine as e
from economics import calcular_custo_operacional
from export import exportar_csv, exportar_excel
from sensitivity import otimizar_naoh, rodar_analise_sensibilidade

Q = {'Fe(3)': 10.0, 'Al': 5.0, 'Mg': 3.0, 'S(6)': 50.0}
P = {'pH': 2.0, 'temperature': 25.0}
MIN = e.obter_minerais(Q)


@pytest.fixture(scope='module')
def tanques():
    return e.rodar_circuito_cascata(P, Q, 'NaOH', MIN, ['Al', 'Mg'])


@pytest.fixture(scope='module')
def otimo():
    return otimizar_naoh(P, Q, 'NaOH', MIN, 'Al', perda_max_pct=1.0)


def test_optimizer_respects_loss_and_counts_naoh(otimo):
    assert otimo['viavel'] and otimo['perda_pct'] <= 1.0
    assert otimo['remocao_pct'] > 70      # 10 de 13 mmol de impurezas são Fe
    assert otimo['naoh_mmol'] > 20


def test_looser_limit_never_removes_less(otimo):
    folgado = otimizar_naoh(P, Q, 'NaOH', MIN, 'Al', perda_max_pct=10.0)
    assert folgado['remocao_pct'] >= otimo['remocao_pct'] - 0.1


def test_saturated_inlet_is_infeasible():
    q = {'Ca': 15.0, 'Al': 5.0, 'S(6)': 50.0}
    assert not otimizar_naoh(P, q, 'NaOH', e.obter_minerais(q), 'Ca')['viavel']


def test_sensitivity_is_informative(otimo):
    _, df = rodar_analise_sensibilidade(P, Q, 'NaOH', MIN, 'Al', otimo['ph'])
    ph = df[df['Variável'] == 'pH de corte']
    assert len(ph) == 4
    assert ph[['ΔRemoção (pp)', 'ΔPerda (pp)']].abs().max().max() > 5


def test_cost_rows_sum_to_total(tanques):
    df, g = calcular_custo_operacional(tanques, metal_ref='Mg')
    assert df['Custo alocado (USD/h)'].sum() == pytest.approx(g['custo_usd_h'])


def test_ore_basis_by_hand(tanques):
    _, g = calcular_custo_operacional(tanques, metal_ref='Mg', teor_pct=1.0, extracao_pct=90.0)
    # 9 kg de Mg lixiviado / (3 mmol/L x 24.305 g/mol)
    assert g['m3_por_t_minerio'] == pytest.approx(9 / 0.072915, rel=1e-3)
    assert g['naoh_kg_t_minerio'] == pytest.approx(g['naoh_g_L'] * g['m3_por_t_minerio'])


def test_exports(tanques):
    csv = pd.read_csv(io.BytesIO(exportar_csv(tanques)))
    assert set(csv['Tanque']) == {1, 2}
    for t in (tanques, tanques[:1]):
        xls = exportar_excel(t, e.calcular_balanco_massa(t), e.calcular_balanco_global(t))
        assert xls[:2] == b'PK'
