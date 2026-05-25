import pandas as pd
from phreeqpython import PhreeqPython
import matplotlib.pyplot as plt

pp = PhreeqPython()

# ==========================================
# 1. O MOTOR TERMODINÂMICO (BACKEND CORE)
# ==========================================
def motor_titulacao_universal(parametros_agua, ions_dissolvidos, titulante, minerais_esperados, produto_alvo):
    solucao_inicial = parametros_agua.copy()
    solucao_inicial.update(ions_dissolvidos)
    agua = pp.add_solution(solucao_inicial)
    
    resultados = []
    base_adicionada = 0.0
    concentracao_inicial_alvo = agua.total(produto_alvo)
    
    print(f"-> Operando Tanque... (Alvo: {produto_alvo} | Início: {concentracao_inicial_alvo:.2f} mmol)")

    while True: 
        estado_atual = {'Reagente_Adicionado_mmol': base_adicionada, 'pH': agua.pH}
        for ion in ions_dissolvidos.keys():
            nome_limpo = ion.split('(')[0]
            estado_atual[f'{nome_limpo}_Dissolvido'] = agua.total(nome_limpo)
            
        resultados.append(estado_atual)
        
        agua.add(titulante, 0.5)
        base_adicionada += 0.5
        
        for mineral in minerais_esperados:
            agua.desaturate(mineral)
            
        # O FREIO INTELIGENTE
        concentracao_atual_alvo = agua.total(produto_alvo)
        if concentracao_atual_alvo < (concentracao_inicial_alvo * 0.99):
            print(f"   [!] Parada Inteligente no pH {agua.pH:.2f}. {produto_alvo} salvo!")
            break
            
        if base_adicionada > 5000:
            print("   [!] Limite de titulação atingido.")
            break

    return pd.DataFrame(resultados)

# ==========================================
# 2. O GERENCIADOR DE CASCATA (ORQUESTRADOR)
# ==========================================
def rodar_circuito_cascata(parametros_fisicos, quimica_inicial, titulante, minerais_esperados, lista_alvos):
    """
    Simula múltiplos tanques em série. O transbordo de um tanque alimenta o próximo.
    """
    resultados_tanques = []
    agua_atual = quimica_inicial.copy()
    ph_atual = parametros_fisicos['pH']
    
    for i, alvo in enumerate(lista_alvos):
        print(f"\n{'='*40}")
        print(f"⚙️ INICIANDO ESTÁGIO {i+1} | OBJETIVO: SALVAR {alvo}")
        print(f"{'='*40}")
        
        fisico_atual = {'pH': ph_atual, 'temperature': parametros_fisicos.get('temperature', 25.0)}
        
        # Roda o motor para o tanque atual
        df_tanque = motor_titulacao_universal(fisico_atual, agua_atual, titulante, minerais_esperados, alvo)
        resultados_tanques.append(df_tanque)
        
        # --- SIMULAÇÃO DO FILTRO PRENSA ---
        # Pega a última gota d'água antes do freio ser puxado
        ultima_linha = df_tanque.iloc[-1]
        ph_atual = ultima_linha['pH']
        
        # Filtra os metais: só passa para o próximo tanque o que continuou dissolvido
        nova_quimica = {}
        for ion in agua_atual.keys():
            coluna = f"{ion.split('(')[0]}_Dissolvido"
            if coluna in ultima_linha:
                nova_quimica[ion] = ultima_linha[coluna]
        
        agua_atual = nova_quimica
        print(f"✓ Transbordo concluído. Água enviada para o próximo estágio com pH {ph_atual:.2f}")

    return resultados_tanques

# ==========================================
# 3. O FRONTEND VISUAL (GRÁFICOS)
# ==========================================
def plotar_resultados(df, titulo="Simulação", ions_para_plotar=None):
    plt.figure(figsize=(10, 5))
    cores = ['red', 'orange', 'blue', 'green', 'purple', 'brown'] 
    
    if ions_para_plotar is None:
        colunas_alvo = [col for col in df.columns if col.endswith('_Dissolvido')]
    else:
        colunas_alvo = [f"{ion}_Dissolvido" for ion in ions_para_plotar if f"{ion}_Dissolvido" in df.columns]
    
    for i, coluna in enumerate(colunas_alvo):
        nome_do_ion = coluna.replace('_Dissolvido', '') 
        plt.plot(df['pH'], df[coluna], label=f'{nome_do_ion}', color=cores[i % len(cores)], linewidth=2.5)

    plt.title(titulo, fontsize=14)
    plt.xlabel('pH da Solução', fontsize=12)
    plt.ylabel('Concentração (mmol)', fontsize=12)
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.show()

# ==========================================
# EXECUTANDO A SIMULAÇÃO INDUSTRIAL COMPLETA
# ==========================================

fisico = {'pH': 2.0, 'temperature': 25.0}

quimica_bruta = {
    'Fe(3)': 10.0,   # Cai no Tanque 1
    'Al': 5.0,       # Cai no Tanque 2
    'Mg': 3.0,       # A NOSSA TERRA RARA SUBSTITUTA (Só cai no Tanque 3)
    'S(6)': 50.0     
}

qual_reagente = 'NaOH' 

# O banco de dados nativo ama a Brucite!
quais_lodos_formam = ['Fe(OH)3(a)', 'Al(OH)3(a)', 'Brucite'] 

# Estágio 1: Salva o Alumínio (e o Ferro vira lodo)
# Estágio 2: Salva o Magnésio (e o Alumínio vira lodo)
ordem_de_cascata = ['Al', 'Mg']

lista_de_dataframes = rodar_circuito_cascata(fisico, quimica_bruta, qual_reagente, quais_lodos_formam, ordem_de_cascata)

# Atualizamos a lista de íons para plotar o 'Mg'
plotar_resultados(lista_de_dataframes[0], titulo="TANQUE 1: Removendo Ferro e Salvando Alumínio", ions_para_plotar=['Fe', 'Al', 'Ca'])
plotar_resultados(lista_de_dataframes[1], titulo="TANQUE 2: Removendo Alumínio e Salvando Magnésio", ions_para_plotar=['Fe', 'Al', 'Ca'])