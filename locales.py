"""
locales.py - User-facing text in English and Brazilian Portuguese.
"""

_COLS_EN = {
    'Estágio': 'Stage', 'Íon': 'Species', 'Papel': 'Role', 'Entrada (mmol)': 'Inlet (mmol)',
    'Saída (mmol)': 'Outlet (mmol)', 'Precipitado (mmol)': 'Precipitated (mmol)',
    'Erro de fechamento (mmol)': 'Closure error (mmol)', 'Remoção (%)': 'Removal (%)',
    'Recuperação (%)': 'Recovery (%)', 'Metal': 'Metal',
    'Precipitado (g/L)': 'Precipitated (g/L)', 'Custo alocado (USD/h)': 'Allocated cost (USD/h)',
    'Custo (USD/kg precipitado)': 'Cost (USD/kg precipitated)',
    'OPEX (USD/ano)': 'OPEX (USD/year)', 'Variável': 'Variable', 'Variação (%)': 'Change (%)',
    'Valor': 'Value', 'Remoção impurezas (%)': 'Impurity removal (%)',
    'Perda alvo (%)': 'Protected loss (%)', 'ΔRemoção (pp)': 'ΔRemoval (pp)',
    'ΔPerda (pp)': 'ΔLoss (pp)', 'Parada': 'Stop',
}

STRINGS = {
    'en': {
        'cols': _COLS_EN,
        'app_subtitle': 'Selective fractionated precipitation in a cascade circuit, powered by PHREEQC '
                        '(Parkhurst & Appelo, 2013).',
        'badge_species': '{n} configurable species',
        'sidebar_header': 'Input Parameters',
        'ph_label': 'Inlet pH',
        'temp_label': 'Temperature (°C)',
        'species_header': 'Inlet Solution Chemistry',
        'species_caption': 'Species dissolved in the feed and their concentrations.',
        'conc_label': '   ↳ {symbol} (mmol/kg water)',
        'ree_header': 'Rare Earth Elements (REE)',
        'ree_caption': 'REE constants in the default database have not been checked against the '
                       'original sources (see docs/VALIDATION.md).',
        'plant_header': 'Circuit Configuration',
        'cascade_toggle': 'Enable multi-stage cascade',
        'cascade_caption': 'Each stage doses base until its protected metal starts to precipitate.',
        'cascade_order_label': 'Stage order (protected metals):',
        'single_target_label': 'Protected metal (Smart Stop):',
        'loss_label': 'Maximum loss of protected metal (%)',
        'loss_help': 'Smart Stop threshold. 1% means: stop when it falls below 99% of the inlet.',
        'ceiling_label': 'pH ceiling',
        'warn_min_species': 'Activate at least 2 species.',
        'warn_min_stages': 'Select at least 1 protected metal.',
        'run_button': 'Run Simulation',
        'spinner_text': 'Computing with PHREEQC...',
        'stale': 'Inputs changed. The results below belong to the previous run; press Run to update.',
        'finished_ok': 'Simulation finished: {n} stage(s).',
        'finished_incomplete': 'A safety limit stopped at least one stage. The result is incomplete.',
        'stop_smart_stop': 'Smart Stop fired. Values shown are from the step just before it.',
        'stop_alvo_saturado': 'the protected metal already precipitates from the feed, before any NaOH.',
        'stop_ph_teto': 'stopped at the pH ceiling. The Smart Stop did not fire.',
        'stop_limite_reagente': 'stopped at the NaOH limit. The Smart Stop did not fire.',
        'stop_tempo': 'stopped at the time limit. The Smart Stop did not fire.',
        'stage_metric_label': 'Stage {n}: protect {target}',
        'tabs': ['Curves', 'Mass balance', 'Economics', 'NaOH optimization', 'Sensitivity', 'Details'],
        'chart_title': 'Stage {n}: dissolved species vs. pH (protect {target})',
        'op_point': 'Operating point',
        'axis_x': 'pH',
        'axis_y': 'Dissolved (mmol/kg water)',
        'mb_global': 'Overall balance',
        'mb_stage': 'Balance per stage',
        'mb_terms': 'Recovery = what stays dissolved. Removal = what precipitated.',
        'btn_csv': 'Download CSV',
        'btn_excel': 'Download Excel',
        'btn_png': 'Download plot {n} (PNG)',
        'error_title': 'The simulation failed.',
        'methodology_header': 'Methodology',
        'methodology_text': (
            '1. The feed is first brought to equilibrium, with no NaOH.\n'
            '2. NaOH is added in steps of 0.5 mmol, down to 0.02 mmol near the stop.\n'
            '3. PHREEQC precipitates every supersaturated mineral; solids leave at once.\n'
            '4. **Smart Stop**: dosing ends when the protected metal falls below the limit '
            '(99% of the inlet by default). The step before is the operating point.\n'
            '5. The PHREEQC solution itself feeds the next stage, so mass and charge are kept.\n\n'
            'Limits: equilibrium only (no kinetics), no Mn or Fe oxidation by air, no '
            'co-precipitation by adsorption.\n\n'
            'Reference: Parkhurst, D.L. and Appelo, C.A.J., 2013. USGS Techniques and Methods 6-A43.'),
        'db_toggle_label': '🗄️ Thermodynamic Database',
        'db_toggle_help': 'phreeqc.dat: freshly formed (amorphous) Fe and Al hydroxides; REE added by this '
                          'project.\n\nllnl.dat: Al precipitates as gibbsite (more crystalline, less '
                          'soluble); Cu(OH)2 and Y(OH)3 added by this project.\n\nAMD-calibrated: phreeqc.dat with Fe and '
                          'Al constants from one acid mine drainage study (Mitchell & Wildeman, 1996), pH 3 to 4.7.\n\n'
                          'Sulfate solids: phreeqc.dat plus schwertmannite (Fe) and basaluminite (Al), from Nordstrom (2020).',
        'preset_header': 'Load Composition Preset',
        'preset_caption': 'Illustrative feeds. Each one replaces all inputs below.',
        'preset_none': '— None —',
        'preset_amd': 'Acid mine drainage',
        'preset_laterite': 'Laterite leach (Fe, Al, Mn, Mg only)',
        'preset_lithium': 'Mg/Ca brine',
        'preset_amd_desc': 'High Fe³⁺, Al³⁺ and sulfate, low pH.',
        'preset_laterite_desc': 'Real liquors also carry Ni and Co, which this simulator does not model.',
        'preset_lithium_desc': 'Mg removal step of a brine. Lithium itself is not modeled.',
        'econ_header': 'Economic Parameters',
        'econ_naoh_price': 'NaOH price (USD/kg)',
        'econ_flow': 'Feed flow (m³/h)',
        'econ_density': 'Solution density (kg/L)',
        'econ_ref': 'Metal of interest in the ore',
        'econ_ref_help': 'Its grade and extraction set how much solution one tonne of ore produces.',
        'econ_grade': 'Ore grade (%)',
        'econ_extraction': 'Leach extraction (%)',
        'econ_naoh': 'NaOH',
        'econ_h': 'Cost (USD/h)',
        'econ_ano': 'Cost (USD/year, 8760 h)',
        'econ_kg_ore': 'kg NaOH / t ore',
        'econ_usd_ore': 'USD / t ore',
        'econ_usd_rec': 'USD / kg of {m} left in solution',
        'econ_note': 'NaOH only. Each stage cost is split by the OH⁻ each metal consumes, so rows add up. '
                     'Grade and extraction are user assumptions.',
        'econ_price_sens': 'Cost at other NaOH prices',
        'opt_caption': 'Removes the most impurities while {alvo} loss stays within the limit. Counts all NaOH.',
        'opt_run': 'Run optimization',
        'opt_ok': 'Best point: pH {ph:.2f}, {naoh_mmol:.2f} mmol NaOH, {remocao_pct:.1f}% of impurities '
                  'removed, {perda_pct:.2f}% of {alvo} lost.',
        'opt_nok': 'No feasible point: {alvo} already precipitates from the feed.',
        'removal': 'Impurity removal',
        'loss': 'Protected-metal loss',
        'sens_caption': 'Changes one input at a time by ±10% and ±20%, including the cutoff pH, with {alvo} protected.',
        'sens_run': 'Run sensitivity analysis',
        'sens_base': 'Base case: cutoff pH {ph_corte:.2f}, removal {remocao_pct:.1f}%, loss {perda_pct:.2f}%.',
        'delta_pp': 'Change (percentage points)',
        'input_change': 'Input change',
    },
    'pt': {
        'cols': {},
        'app_subtitle': 'Precipitação fracionada seletiva em circuito de cascata, com PHREEQC '
                        '(Parkhurst & Appelo, 2013).',
        'badge_species': '{n} espécies configuráveis',
        'sidebar_header': 'Parâmetros de Entrada',
        'ph_label': 'pH de entrada',
        'temp_label': 'Temperatura (°C)',
        'species_header': 'Química da Solução de Entrada',
        'species_caption': 'Espécies dissolvidas na alimentação e suas concentrações.',
        'conc_label': '   ↳ {symbol} (mmol/kg de água)',
        'ree_header': 'Terras Raras (REE)',
        'ree_caption': 'As constantes de REE do banco padrão não foram conferidas nas fontes '
                       'originais (ver docs/VALIDATION.md).',
        'plant_header': 'Configuração do Circuito',
        'cascade_toggle': 'Habilitar cascata multi-estágio',
        'cascade_caption': 'Cada estágio recebe base até o metal protegido começar a precipitar.',
        'cascade_order_label': 'Ordem dos estágios (metais protegidos):',
        'single_target_label': 'Metal protegido (Smart Stop):',
        'loss_label': 'Perda máxima do metal protegido (%)',
        'loss_help': 'Limite do Smart Stop. 1% significa: parar abaixo de 99% da entrada.',
        'ceiling_label': 'Teto de pH',
        'warn_min_species': 'Ative pelo menos 2 espécies.',
        'warn_min_stages': 'Selecione pelo menos 1 metal protegido.',
        'run_button': 'Executar Simulação',
        'spinner_text': 'Calculando com o PHREEQC...',
        'stale': 'As entradas mudaram. Os resultados abaixo são da execução anterior; execute de novo.',
        'finished_ok': 'Simulação concluída: {n} estágio(s).',
        'finished_incomplete': 'Um limite de segurança parou ao menos um estágio. Resultado incompleto.',
        'stop_smart_stop': 'Smart Stop acionado. Os valores são do passo imediatamente anterior.',
        'stop_alvo_saturado': 'o metal protegido já precipita da alimentação, antes de qualquer NaOH.',
        'stop_ph_teto': 'parou no teto de pH. O Smart Stop não foi acionado.',
        'stop_limite_reagente': 'parou no limite de NaOH. O Smart Stop não foi acionado.',
        'stop_tempo': 'parou no limite de tempo. O Smart Stop não foi acionado.',
        'stage_metric_label': 'Estágio {n}: proteger {target}',
        'tabs': ['Curvas', 'Balanço de massa', 'Economia', 'Otimização de NaOH', 'Sensibilidade', 'Detalhes'],
        'chart_title': 'Estágio {n}: espécies dissolvidas vs. pH (proteger {target})',
        'op_point': 'Ponto de operação',
        'axis_x': 'pH',
        'axis_y': 'Dissolvido (mmol/kg de água)',
        'mb_global': 'Balanço global',
        'mb_stage': 'Balanço por estágio',
        'mb_terms': 'Recuperação = o que fica dissolvido. Remoção = o que precipitou.',
        'btn_csv': 'Baixar CSV',
        'btn_excel': 'Baixar Excel',
        'btn_png': 'Baixar gráfico {n} (PNG)',
        'error_title': 'A simulação falhou.',
        'methodology_header': 'Metodologia',
        'methodology_text': (
            '1. A alimentação é levada ao equilíbrio, ainda sem NaOH.\n'
            '2. O NaOH entra em passos de 0,5 mmol, até 0,02 mmol perto da parada.\n'
            '3. O PHREEQC precipita todo mineral supersaturado; o sólido sai na hora.\n'
            '4. **Smart Stop**: a dosagem acaba quando o metal protegido cai abaixo do limite '
            '(99% da entrada, por padrão). O passo anterior é o ponto de operação.\n'
            '5. A própria solução do PHREEQC alimenta o próximo estágio, conservando massa e carga.\n\n'
            'Limites: só equilíbrio (sem cinética), sem oxidação de Mn ou Fe pelo ar, sem '
            'coprecipitação por adsorção.\n\n'
            'Referência: Parkhurst, D.L. and Appelo, C.A.J., 2013. USGS Techniques and Methods 6-A43.'),
        'db_toggle_label': '🗄️ Banco Termodinâmico',
        'db_toggle_help': 'phreeqc.dat: hidróxidos de Fe e Al recém-formados (amorfos); REE adicionadas '
                          'pelo projeto.\n\nllnl.dat: Al precipita como gibbsita (mais cristalina, menos '
                          'solúvel); Cu(OH)2 e Y(OH)3 adicionados pelo projeto.\n\nAMD-calibrated: phreeqc.dat com as '
                          'constantes de Fe e Al de um estudo de drenagem ácida (Mitchell e Wildeman, 1996), pH 3 a 4,7.\n\n'
                          'Sólidos com sulfato: phreeqc.dat mais schwertmannita (Fe) e basaluminita (Al), de Nordstrom (2020).',
        'preset_header': 'Carregar Preset de Composição',
        'preset_caption': 'Composições ilustrativas. Cada uma substitui todas as entradas abaixo.',
        'preset_none': '— Nenhum —',
        'preset_amd': 'Drenagem ácida de mina',
        'preset_laterite': 'Lixiviado de laterita (só Fe, Al, Mn, Mg)',
        'preset_lithium': 'Salmoura Mg/Ca',
        'preset_amd_desc': 'Alto Fe³⁺, Al³⁺ e sulfato, pH baixo.',
        'preset_laterite_desc': 'Licores reais também têm Ni e Co, que o simulador não modela.',
        'preset_lithium_desc': 'Etapa de remoção de Mg de uma salmoura. O lítio não é modelado.',
        'econ_header': 'Parâmetros Econômicos',
        'econ_naoh_price': 'Preço do NaOH (USD/kg)',
        'econ_flow': 'Vazão de alimentação (m³/h)',
        'econ_density': 'Densidade da solução (kg/L)',
        'econ_ref': 'Metal de interesse no minério',
        'econ_ref_help': 'Seu teor e extração definem quanta solução uma tonelada de minério gera.',
        'econ_grade': 'Teor do minério (%)',
        'econ_extraction': 'Extração na lixiviação (%)',
        'econ_naoh': 'NaOH',
        'econ_h': 'Custo (USD/h)',
        'econ_ano': 'Custo (USD/ano, 8760 h)',
        'econ_kg_ore': 'kg NaOH / t minério',
        'econ_usd_ore': 'USD / t minério',
        'econ_usd_rec': 'USD / kg de {m} que fica em solução',
        'econ_note': 'Só NaOH. O custo do estágio é dividido pelo OH⁻ que cada metal consome, então as '
                     'linhas somam o total. Teor e extração são hipóteses do usuário.',
        'econ_price_sens': 'Custo com outros preços de NaOH',
        'opt_caption': 'Remove o máximo de impurezas mantendo a perda de {alvo} no limite. Conta todo o NaOH.',
        'opt_run': 'Executar otimização',
        'opt_ok': 'Melhor ponto: pH {ph:.2f}, {naoh_mmol:.2f} mmol de NaOH, {remocao_pct:.1f}% das impurezas '
                  'removidas, {perda_pct:.2f}% de {alvo} perdido.',
        'opt_nok': 'Nenhum ponto viável: {alvo} já precipita da alimentação.',
        'removal': 'Remoção de impurezas',
        'loss': 'Perda do metal protegido',
        'sens_caption': 'Muda uma entrada por vez em ±10% e ±20%, inclusive o pH de corte, protegendo {alvo}.',
        'sens_run': 'Executar análise de sensibilidade',
        'sens_base': 'Caso base: pH de corte {ph_corte:.2f}, remoção {remocao_pct:.1f}%, perda {perda_pct:.2f}%.',
        'delta_pp': 'Mudança (pontos percentuais)',
        'input_change': 'Mudança na entrada',
    },
}
