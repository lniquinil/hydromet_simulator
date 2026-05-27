"""
locales.py — Internationalization strings for the Hydromet Simulator.

Provides PT-BR and EN dictionaries for all user-facing text.
Usage:
    from locales import STRINGS
    t = STRINGS['en']  # or 'pt'
    st.title(t['app_title'])
"""

STRINGS = {
    # =====================================================================
    # ENGLISH — Technical / Academic register
    # =====================================================================
    'en': {
        # Page config
        'page_title': 'Hydromet Simulator — Selective Precipitation',

        # Header
        'app_title': 'Hydromet Simulator',
        'app_subtitle': (
            '**Selective Fractionated Precipitation in Cascade Circuit** — '
            'Thermodynamic speciation model for polymetallic brine treatment '
            'powered by PHREEQC (Parkhurst & Appelo, 2013).'
        ),

        # Sidebar — physical parameters
        'sidebar_header': 'Input Parameters',
        'ph_label': 'Initial pH',
        'temp_label': 'Temperature (°C)',

        # Sidebar — chemistry
        'species_header': 'Inlet Solution Chemistry',
        'species_caption': 'Select dissolved species present in the feed solution and set their initial concentrations.',
        'conc_label': '   ↳ {symbol} concentration (mmol/L)',

        # Sidebar — plant config
        'plant_header': 'Circuit Configuration',
        'cascade_toggle': 'Enable multi-stage cascade circuit',
        'cascade_caption': (
            'Define the stage sequence. At each stage, base is added until '
            'the protected species reaches its precipitation threshold (Smart Stop).'
        ),
        'cascade_order_label': 'Stage order (protected species):',
        'single_target_label': 'Protected species (Smart Stop):',

        # Validation
        'warn_min_species': 'Activate at least 2 dissolved species for a valid simulation.',
        'warn_min_stages': 'Select at least 1 stage in the cascade sequence.',

        # Simulation button
        'run_button': 'Run Simulation',
        'spinner_text': 'Computing thermodynamic equilibrium via PHREEQC...',

        # Results — cascade
        'cascade_success': 'Cascade simulation completed — {n} stage(s)',
        'stage_metric_label': 'Stage {n} — Protect {target}',
        'stage_tab_label': 'Stage {n}: {target}',
        'warn_saturated': '{target} was already saturated at inlet conditions — only 1 data point.',
        'chart_title_cascade': 'Stage {n}: Dissolved Species vs. pH (protect {target})',

        # Results — single tank
        'single_success': 'Single-stage simulation completed.',
        'metric_ph': 'pH at Cutoff',
        'metric_naoh': 'NaOH Consumed',
        'warn_precipitating': '{target} is already precipitating at inlet pH.',
        'chart_title_single': 'Single Stage: Dissolved Species vs. pH (protect {target})',

        # Mass balance
        'mass_balance_header': 'Mass Balance Summary',
        'col_stage': 'Stage',
        'col_ion': 'Species',
        'col_input': 'Inlet (mmol)',
        'col_output': 'Outlet (mmol)',
        'col_precipitated': 'Precipitated (mmol)',
        'col_removal': 'Removal (%)',

        # Export
        'export_header': 'Export Results',
        'btn_csv': 'Download CSV',
        'btn_excel': 'Download Excel',
        'btn_png': 'Plot — Stage {n} (PNG)',
        'btn_png_single': 'Download Plot (PNG)',

        # Technical details
        'details_header': 'Simulation Parameters & Methodology',
        'detail_engine': 'Thermodynamic engine',
        'detail_reagent': 'Titrant',
        'detail_increment': 'Titration step',
        'detail_minerals': 'Equilibrium phases (desaturation)',
        'detail_active': 'Active species',
        'detail_cascade': 'Cascade sequence',
        'detail_target': 'Protected species (Smart Stop)',
        'detail_ph': 'Initial pH',
        'detail_temp': 'Temperature (°C)',

        # Chart axes
        'axis_x': 'Solution pH',
        'axis_y': 'Dissolved concentration (mmol·L⁻¹)',

        # Errors
        'error_title': 'Simulation Error: PHREEQC rejected one or more input parameters.',
        'error_detail': 'Technical detail: {e}',
        'error_trace': 'Full stack trace',

        # Methodology
        'methodology_header': 'Methodology',
        'methodology_text': (
            'Each simulation step consists of: **(1)** incremental addition of '
            'NaOH to the solution; **(2)** PHREEQC equilibrium speciation '
            'calculation; **(3)** forced desaturation of supersaturated mineral '
            'phases (simulating press-filter solid/liquid separation); '
            '**(4)** evaluation of the Smart Stop criterion — the titration '
            'halts when the protected species concentration drops below 99% '
            'of its initial value, indicating the onset of co-precipitation.\n\n'
            '**Reference:** Parkhurst, D.L. and Appelo, C.A.J., 2013. '
            'Description of input and examples for PHREEQC version 3. '
            'U.S. Geological Survey Techniques and Methods, book 6, chap. A43.'
        ),

        # Language selector
        'lang_label': 'Language',

        # Database toggle
        'db_toggle_label': '\U0001f5c4\ufe0f Thermodynamic Database',
        'db_toggle_help': (
            'phreeqc.dat: USGS standard database (default). REE phases injected via '
            'custom thermodynamic data (Wood 1990, Sholkovitz 1992).\n\n'
            'llnl.dat: Lawrence Livermore National Laboratory database. Larger '
            'species coverage, includes native REE hydroxide phases. Recommended '
            'for cross-validation of REE precipitation results.'
        ),
        'db_badge_phreeqc': 'PHREEQC (USGS)',
        'db_badge_llnl': 'LLNL (Lawrence Livermore)',

        # REE section
        'ree_header': 'Rare Earth Elements (REE)',
        'ree_caption': (
            'REE precipitate as trivalent hydroxides in the pH 6\u20138 range, '
            'after Fe\u00b3\u207a and Al\u00b3\u207a. Typical concentrations are 10\u2013100x '
            'lower than base metals. Precipitation order (lanthanide contraction): '
            'Sm < Nd < Pr < Ce < La.'
        ),

        # Composition presets
        'preset_header': 'Load Composition Preset',
        'preset_caption': 'Pre-fill the sidebar with a typical industrial brine composition.',
        'preset_none': '— None —',
        'preset_amd': 'AMD Brine (Acid Mine Drainage)',
        'preset_laterite': 'Laterite Leach Liquor',
        'preset_lithium': 'Lithium Brine (Li/Mg separation)',
        'preset_amd_desc': 'High Fe³⁺ and Al³⁺ from sulfidic ore oxidation. Low pH, high sulfate.',
        'preset_laterite_desc': 'Ni, Co, Mn and Mg from heap leach of laterite ore.',
        'preset_lithium_desc': 'High Mg/Li ratio brine from evaporite deposit. Mg removal target.',
        'preset_loaded': 'Preset loaded. Adjust concentrations if needed, then run the simulation.',

        # Economic Analysis sidebar inputs
        'econ_header': 'Economic Parameters',
        'econ_naoh_price': 'NaOH price (USD/kg)',
        'econ_flow': 'Feed flow rate (m³/h)',
        'econ_density': 'Solution density (kg/L)',

        # Economic Analysis results
        'econ_section_header': '💰 Economic Analysis (OPEX)',
        'econ_metric_naoh_h': 'NaOH consumed',
        'econ_metric_cost_h': 'Cost (USD/h)',
        'econ_metric_cost_ano': 'Annual OPEX',
        'econ_table_caption': 'Cost breakdown per stage and recovered metal',
        'econ_col_stage': 'Stage',
        'econ_col_metal': 'Metal',
        'econ_col_naoh_gL': 'NaOH (g/L)',
        'econ_col_naoh_kgton': 'NaOH (kg/ton)',
        'econ_col_precip': 'Precipitated (g/L)',
        'econ_col_cost_h': 'Cost NaOH (USD/h)',
        'econ_col_cost_kg': 'Cost (USD/kg metal)',

        # Sensitivity Analysis sidebar
        'sens_toggle': 'Run Sensitivity Analysis',
        'sens_toggle_caption': 'Evaluates ±10%/±20% variations in pH, temperature, and all feed concentrations.',

        # Sensitivity Analysis results
        'sens_section_header': '📊 Sensitivity Analysis',
        'sens_spinner': 'Running sensitivity sweep (±10%, ±20%) across all parameters...',
        'sens_base_case': 'Base case recovery (no variation)',
        'sens_tornado_title': 'Impact on {alvo} Recovery — Tornado Chart',
        'sens_tornado_xlabel': 'ΔRecovery (percentage points)',
        'sens_table_caption': 'Full sensitivity results',
        'sens_download': 'Download Sensitivity Results (CSV)',

        # NaOH Optimization sidebar
        'optim_toggle': 'Run NaOH Optimization',
        'optim_toggle_caption': 'Finds the minimum NaOH that achieves the target recovery constraint.',
        'optim_constraint': 'Minimum recovery constraint (%)',

        # NaOH Optimization results
        'optim_section_header': '⚙️ NaOH Consumption Optimization',
        'optim_spinner': 'Sweeping initial pH to minimize NaOH...',
        'optim_result_ok': '✅ Optimal point found — pH {ph:.2f} | NaOH: {naoh:.1f} mmol | Recovery {alvo}: {rec:.1f}%',
        'optim_result_nok': '⚠️ No point achieves {constraint:.0f}% recovery. Best: pH {ph:.2f} | Recovery: {rec:.1f}%',
        'optim_curve_title': 'NaOH Consumption vs. Recovery — {alvo}',
        'optim_xlabel': 'NaOH consumed (mmol)',
        'optim_ylabel': 'Recovery {alvo} (%)',
    },


    # =====================================================================
    # PORTUGUÊS BRASILEIRO — Registro técnico formal
    # =====================================================================
    'pt': {
        # Page config
        'page_title': 'Hydromet Simulator — Precipitação Seletiva',

        # Header
        'app_title': 'Hydromet Simulator',
        'app_subtitle': (
            '**Precipitação Fracionada Seletiva em Circuito de Cascata** — '
            'Modelo de especiação termodinâmica para tratamento de salmouras '
            'polimetálicas via PHREEQC (Parkhurst & Appelo, 2013).'
        ),

        # Sidebar — physical parameters
        'sidebar_header': 'Parâmetros de Entrada',
        'ph_label': 'pH Inicial',
        'temp_label': 'Temperatura (°C)',

        # Sidebar — chemistry
        'species_header': 'Química da Solução de Entrada',
        'species_caption': 'Selecione as espécies dissolvidas presentes na alimentação e defina suas concentrações iniciais.',
        'conc_label': '   ↳ Concentração de {symbol} (mmol/L)',

        # Sidebar — plant config
        'plant_header': 'Configuração do Circuito',
        'cascade_toggle': 'Habilitar circuito de cascata multi-estágio',
        'cascade_caption': (
            'Defina a sequência de estágios. Em cada estágio, a base é adicionada até '
            'que a espécie protegida atinja seu limiar de precipitação (Smart Stop).'
        ),
        'cascade_order_label': 'Ordem dos estágios (espécie protegida):',
        'single_target_label': 'Espécie protegida (Smart Stop):',

        # Validation
        'warn_min_species': 'Ative pelo menos 2 espécies dissolvidas para uma simulação válida.',
        'warn_min_stages': 'Selecione pelo menos 1 estágio na sequência de cascata.',

        # Simulation button
        'run_button': 'Executar Simulação',
        'spinner_text': 'Calculando equilíbrio termodinâmico via PHREEQC...',

        # Results — cascade
        'cascade_success': 'Simulação em cascata concluída — {n} estágio(s)',
        'stage_metric_label': 'Estágio {n} — Proteger {target}',
        'stage_tab_label': 'Estágio {n}: {target}',
        'warn_saturated': '{target} já estava saturado nas condições de entrada — apenas 1 ponto.',
        'chart_title_cascade': 'Estágio {n}: Concentração Dissolvida vs. pH (proteger {target})',

        # Results — single tank
        'single_success': 'Simulação de estágio único concluída.',
        'metric_ph': 'pH no Corte',
        'metric_naoh': 'NaOH Consumido',
        'warn_precipitating': '{target} já está precipitando no pH de entrada.',
        'chart_title_single': 'Estágio Único: Concentração Dissolvida vs. pH (proteger {target})',

        # Mass balance
        'mass_balance_header': 'Balanço de Massa',
        'col_stage': 'Estágio',
        'col_ion': 'Espécie',
        'col_input': 'Entrada (mmol)',
        'col_output': 'Saída (mmol)',
        'col_precipitated': 'Precipitado (mmol)',
        'col_removal': 'Remoção (%)',

        # Export
        'export_header': 'Exportar Resultados',
        'btn_csv': 'Baixar CSV',
        'btn_excel': 'Baixar Excel',
        'btn_png': 'Gráfico — Estágio {n} (PNG)',
        'btn_png_single': 'Baixar Gráfico (PNG)',

        # Technical details
        'details_header': 'Parâmetros e Metodologia da Simulação',
        'detail_engine': 'Motor termodinâmico',
        'detail_reagent': 'Titulante',
        'detail_increment': 'Passo de titulação',
        'detail_minerals': 'Fases em equilíbrio (desaturação)',
        'detail_active': 'Espécies ativas',
        'detail_cascade': 'Sequência de cascata',
        'detail_target': 'Espécie protegida (Smart Stop)',
        'detail_ph': 'pH inicial',
        'detail_temp': 'Temperatura (°C)',

        # Chart axes
        'axis_x': 'pH da Solução',
        'axis_y': 'Concentração dissolvida (mmol·L⁻¹)',

        # Errors
        'error_title': 'Erro de Simulação: O PHREEQC rejeitou um ou mais parâmetros de entrada.',
        'error_detail': 'Detalhe técnico: {e}',
        'error_trace': 'Stack trace completo',

        # Methodology
        'methodology_header': 'Metodologia',
        'methodology_text': (
            'Cada passo de simulação consiste em: **(1)** adição incremental de '
            'NaOH à solução; **(2)** cálculo de especiação em equilíbrio via PHREEQC; '
            '**(3)** desaturação forçada de fases minerais supersaturadas '
            '(simulando separação sólido/líquido por filtro-prensa); '
            '**(4)** avaliação do critério Smart Stop — a titulação é interrompida '
            'quando a concentração da espécie protegida cai abaixo de 99% do seu '
            'valor inicial, indicando o início da co-precipitação.\n\n'
            '**Referência:** Parkhurst, D.L. and Appelo, C.A.J., 2013. '
            'Description of input and examples for PHREEQC version 3. '
            'U.S. Geological Survey Techniques and Methods, book 6, chap. A43.'
        ),

        # Language selector
        'lang_label': 'Idioma',

        # Database toggle
        'db_toggle_label': '\U0001f5c4\ufe0f Banco Termodin\u00e2mico',
        'db_toggle_help': (
            'phreeqc.dat: banco padr\u00e3o USGS. Fases de REE injetadas via dados '
            'termodin\u00e2micos customizados (Wood 1990, Sholkovitz 1992).\n\n'
            'llnl.dat: banco do Lawrence Livermore National Laboratory. Maior cobertura '
            'de esp\u00e9cies, inclui fases nativas de hidr\u00f3xidos de REE. Recomendado '
            'para valida\u00e7\u00e3o cruzada dos resultados de precipita\u00e7\u00e3o de REE.'
        ),
        'db_badge_phreeqc': 'PHREEQC (USGS)',
        'db_badge_llnl': 'LLNL (Lawrence Livermore)',

        # REE section
        'ree_header': 'Terras Raras (REE)',
        'ree_caption': (
            'REE precipitam como hidr\u00f3xidos trivalentes na faixa de pH 6\u20138, '
            'ap\u00f3s Fe\u00b3\u207a e Al\u00b3\u207a. Concentra\u00e7\u00f5es t\u00edpicas s\u00e3o 10\u2013100x '
            'menores que os metais base. Ordem de precipita\u00e7\u00e3o (contra\u00e7\u00e3o '
            'lantan\u00eddica): Sm < Nd < Pr < Ce < La.'
        ),

        # Presets de composição
        'preset_header': 'Carregar Preset de Composição',
        'preset_caption': 'Preencha a sidebar com uma composição típica de salmoura industrial.',
        'preset_none': '— Nenhum —',
        'preset_amd': 'Salmoura AMD (Drenagem Ácida de Mina)',
        'preset_laterite': 'Lixiviado de Laterita',
        'preset_lithium': 'Salmoura de Lítio (separação Li/Mg)',
        'preset_amd_desc': 'Alto Fe³⁺ e Al³⁺ da oxidação de minério sulfetado. Baixo pH, alto sulfato.',
        'preset_laterite_desc': 'Ni, Co, Mn e Mg de lixiviação em pilha de minério de laterita.',
        'preset_lithium_desc': 'Salmoura com alta razão Mg/Li de depósito evaporítico. Foco na remoção de Mg.',
        'preset_loaded': 'Preset carregado. Ajuste as concentrações se necessário e execute a simulação.',

        # Parâmetros econômicos (sidebar)
        'econ_header': 'Parâmetros Econômicos',
        'econ_naoh_price': 'Preço do NaOH (USD/kg)',
        'econ_flow': 'Vazão de alimentação (m³/h)',
        'econ_density': 'Densidade da solução (kg/L)',

        # Análise Econômica (resultados)
        'econ_section_header': '💰 Análise Econômica (OPEX)',
        'econ_metric_naoh_h': 'NaOH consumido',
        'econ_metric_cost_h': 'Custo (USD/h)',
        'econ_metric_cost_ano': 'OPEX Anual',
        'econ_table_caption': 'Detalhamento de custo por estágio e metal recuperado',
        'econ_col_stage': 'Estágio',
        'econ_col_metal': 'Metal',
        'econ_col_naoh_gL': 'NaOH (g/L)',
        'econ_col_naoh_kgton': 'NaOH (kg/ton)',
        'econ_col_precip': 'Precipitado (g/L)',
        'econ_col_cost_h': 'Custo NaOH (USD/h)',
        'econ_col_cost_kg': 'Custo (USD/kg metal)',

        # Análise de Sensibilidade (sidebar)
        'sens_toggle': 'Executar Análise de Sensibilidade',
        'sens_toggle_caption': 'Avalia variações de ±10%/±20% no pH, temperatura e concentrações de entrada.',

        # Análise de Sensibilidade (resultados)
        'sens_section_header': '📊 Análise de Sensibilidade',
        'sens_spinner': 'Executando varredura de sensibilidade (±10%, ±20%) sobre todos os parâmetros...',
        'sens_base_case': 'Recuperação no caso base (sem variação)',
        'sens_tornado_title': 'Impacto na Recuperação de {alvo} — Gráfico Tornado',
        'sens_tornado_xlabel': 'ΔRecuperação (pontos percentuais)',
        'sens_table_caption': 'Resultados completos da análise de sensibilidade',
        'sens_download': 'Baixar Resultados (CSV)',

        # Otimização de NaOH (sidebar)
        'optim_toggle': 'Executar Otimização de NaOH',
        'optim_toggle_caption': 'Encontra o mínimo de NaOH que atinge o constraint de recuperação definido.',
        'optim_constraint': 'Recuperação mínima desejada (%)',

        # Otimização de NaOH (resultados)
        'optim_section_header': '⚙️ Otimização do Consumo de NaOH',
        'optim_spinner': 'Varrendo pH inicial para minimizar NaOH...',
        'optim_result_ok': '✅ Ponto ótimo encontrado — pH {ph:.2f} | NaOH: {naoh:.1f} mmol | Recuperação {alvo}: {rec:.1f}%',
        'optim_result_nok': '⚠️ Nenhum ponto atinge {constraint:.0f}% de recuperação. Melhor: pH {ph:.2f} | Rec.: {rec:.1f}%',
        'optim_curve_title': 'Consumo de NaOH vs. Recuperação — {alvo}',
        'optim_xlabel': 'NaOH consumido (mmol)',
        'optim_ylabel': 'Recuperação {alvo} (%)',
    },
}

