import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from phreeqpython import PhreeqPython

# Configuração da Página Web
st.set_page_config(page_title="Simulador de Hidrometalurgia", layout="wide")

# Inicializa o motor (Streamlit roda o script de cima a baixo toda vez que o usuário clica em algo)
@st.cache_resource # Isso faz o motor carregar só 1 vez e deixa o site muito rápido!
def carregar_motor():
    return PhreeqPython()

pp = carregar_motor()

# ==========================================
# O NOSSO BACKEND INTACTO
# ==========================================
def motor_titulacao_universal(parametros_agua, ions_dissolvidos, titulante, minerais_esperados, produto_alvo):
    solucao = parametros_agua.copy()
    solucao.update(ions_dissolvidos)
    agua = pp.add_solution(solucao)
    resultados = []
    base_adicionada = 0.0
    concentracao_inicial_alvo = agua.total(produto_alvo)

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
            
        concentracao_atual_alvo = agua.total(produto_alvo)
        if concentracao_atual_alvo < (concentracao_inicial_alvo * 0.99):
            break
        if base_adicionada > 5000:
            break

    return pd.DataFrame(resultados)

def rodar_circuito_cascata(parametros_fisicos, quimica_inicial, titulante, minerais_esperados, lista_alvos):
    resultados_tanques = []
    agua_atual = quimica_inicial.copy()
    ph_atual = parametros_fisicos['pH']
    
    for alvo in lista_alvos:
        fisico_atual = {'pH': ph_atual, 'temperature': parametros_fisicos.get('temperature', 25.0)}
        df_tanque = motor_titulacao_universal(fisico_atual, agua_atual, titulante, minerais_esperados, alvo)
        resultados_tanques.append((alvo, df_tanque)) # Guarda o nome do alvo e a tabela
        
        ultima_linha = df_tanque.iloc[-1]
        ph_atual = ultima_linha['pH']
        
        nova_quimica = {}
        for ion in agua_atual.keys():
            coluna = f"{ion.split('(')[0]}_Dissolvido"
            if coluna in ultima_linha:
                nova_quimica[ion] = ultima_linha[coluna]
        agua_atual = nova_quimica

    return resultados_tanques

# Adaptação da função gráfica para a Web (Streamlit não usa plt.show())
def criar_grafico(df, titulo, ions_para_plotar):
    fig, ax = plt.subplots(figsize=(10, 5))
    cores = ['red', 'orange', 'blue', 'green', 'purple', 'brown'] 
    
    colunas_alvo = [f"{ion}_Dissolvido" for ion in ions_para_plotar if f"{ion}_Dissolvido" in df.columns]
    
    for i, coluna in enumerate(colunas_alvo):
        nome_do_ion = coluna.replace('_Dissolvido', '') 
        ax.plot(df['pH'], df[coluna], label=f'{nome_do_ion}', color=cores[i % len(cores)], linewidth=2.5)

    ax.set_title(titulo, fontsize=14)
    ax.set_xlabel('pH da Solução', fontsize=12)
    ax.set_ylabel('Concentração (mmol)', fontsize=12)
    ax.legend()
    ax.grid(True, linestyle='--', alpha=0.7)
    return fig

# ==========================================
# O FRONTEND VISUAL (A CARA DO SEU APP)
# ==========================================
st.title("🧪 Simulador de Hidrometalurgia: Precipitação Fracionada")
st.markdown("Bem-vindo ao Gêmeo Digital. Configure os parâmetros da água bruta no painel lateral e inicie o tratamento em cascata.")

# Painel Lateral (Inputs do Usuário)
st.sidebar.header("Parâmetros Iniciais")
ph_inicial = st.sidebar.slider("pH Inicial", 0.0, 5.0, 2.0, 0.1)
temp = st.sidebar.number_input("Temperatura (°C)", value=25.0)

st.sidebar.markdown("---")
st.sidebar.subheader("Concentração de Metais (mmol)")
fe_input = st.sidebar.number_input("Ferro Férrico - Fe(3)", value=10.0)
al_input = st.sidebar.number_input("Alumínio - Al", value=5.0)
ca_input = st.sidebar.number_input("Cálcio - Ca", value=15.0)
s_input = st.sidebar.number_input("Sulfato - S(6)", value=5.0)

st.sidebar.markdown("---")
st.sidebar.subheader("Configuração da Planta")
usar_cascata = st.sidebar.checkbox("Habilitar Tratamento em Cascata", value=False)

# Se não for cascata, o usuário escolhe quem quer salvar no tanque único
if not usar_cascata:
    alvo_simples = st.sidebar.selectbox("Produto a salvar (Freio Inteligente):", ['Al', 'Ca'])

# O Botão de Ação Protegido e Dinâmico
if st.button("▶️ Iniciar Simulação da Planta", type="primary"):
    with st.spinner("Calculando termodinâmica. Aguarde..."):
        
        fisico = {'pH': ph_inicial, 'temperature': temp}
        quimica_bruta = {'Fe(3)': fe_input, 'Al': al_input, 'Ca': ca_input, 'S(6)': s_input}
        
        qual_reagente = 'NaOH' 
        quais_lodos_formam = ['Fe(OH)3(a)', 'Al(OH)3(a)', 'Gypsum'] 

        try:
            if usar_cascata:
                ordem_de_cascata = ['Al', 'Ca']
                resultados = rodar_circuito_cascata(fisico, quimica_bruta, qual_reagente, quais_lodos_formam, ordem_de_cascata)
                
                st.success("Simulação em Cascata concluída!")
                col1, col2 = st.columns(2)
                
                with col1:
                    alvo1, df1 = resultados[0]
                    # Aviso de segurança se o gráfico ficar vazio por saturação
                    if len(df1) < 2: st.warning(f"O {alvo1} já estava saturado no início!")
                    fig1 = criar_grafico(df1, f"Tanque 1: Salvando {alvo1}", ['Fe', 'Al', 'Ca'])
                    st.pyplot(fig1)
                    
                with col2:
                    alvo2, df2 = resultados[1]
                    if len(df2) < 2: st.warning(f"O {alvo2} já estava saturado! Água muito concentrada.")
                    fig2 = criar_grafico(df2, f"Tanque 2: Salvando {alvo2}", ['Fe', 'Al', 'Ca'])
                    st.pyplot(fig2)
            
            else:
                # MODO TANQUE ÚNICO
                df_unico = motor_titulacao_universal(fisico, quimica_bruta, qual_reagente, quais_lodos_formam, alvo_simples)
                st.success("Simulação de Tanque Único concluída!")
                
                if len(df_unico) < 2: st.warning(f"O {alvo_simples} já começou precipitando!")
                
                fig_unica = criar_grafico(df_unico, f"Tanque Único: Freio ativado para {alvo_simples}", ['Fe', 'Al', 'Ca'])
                st.pyplot(fig_unica)
                
        except Exception as e:
            st.error("🚨 Erro de Simulação: O banco de dados rejeitou um dos parâmetros.")
            st.warning(f"Detalhe técnico: {e}")