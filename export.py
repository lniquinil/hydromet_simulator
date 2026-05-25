"""
export.py — Módulo de exportação do Hydromet Simulator.

Gera arquivos CSV, Excel e PNG para download via Streamlit.
"""

import io
import pandas as pd
import matplotlib.pyplot as plt


def exportar_csv(resultados_tanques):
    """Exporta resultados de todos os tanques como CSV.

    Args:
        resultados_tanques: lista de tuplas (nome_alvo, pd.DataFrame)

    Returns:
        bytes prontos para st.download_button
    """
    buffer = io.StringIO()

    for i, (alvo, df) in enumerate(resultados_tanques, start=1):
        buffer.write(f"# Tanque {i} — Alvo: {alvo}\n")
        df.to_csv(buffer, index=False)
        buffer.write("\n")

    return buffer.getvalue().encode('utf-8')


def exportar_excel(resultados_tanques, balanco_df=None):
    """Exporta resultados como planilha Excel com uma aba por tanque.

    Args:
        resultados_tanques: lista de tuplas (nome_alvo, pd.DataFrame)
        balanco_df: pd.DataFrame com balanço de massa (opcional)

    Returns:
        bytes prontos para st.download_button
    """
    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
        for i, (alvo, df) in enumerate(resultados_tanques, start=1):
            nome_aba = f'Tanque {i} - {alvo}'
            # Nome de aba limitado a 31 caracteres no Excel
            df.to_excel(writer, sheet_name=nome_aba[:31], index=False)

            # Formatação básica
            workbook = writer.book
            worksheet = writer.sheets[nome_aba[:31]]

            # Formato de cabeçalho
            header_fmt = workbook.add_format({
                'bold': True,
                'bg_color': '#2D3748',
                'font_color': '#FFFFFF',
                'border': 1,
            })
            for col_num, col_name in enumerate(df.columns):
                worksheet.write(0, col_num, col_name, header_fmt)

            # Ajusta largura das colunas
            for col_num, col_name in enumerate(df.columns):
                max_len = max(len(str(col_name)), df[col_name].astype(str).map(len).max())
                worksheet.set_column(col_num, col_num, min(max_len + 2, 25))

        # Aba de balanço de massa
        if balanco_df is not None and not balanco_df.empty:
            balanco_df.to_excel(writer, sheet_name='Balanço de Massa', index=False)

            worksheet_bal = writer.sheets['Balanço de Massa']
            header_fmt_bal = workbook.add_format({
                'bold': True,
                'bg_color': '#2B6CB0',
                'font_color': '#FFFFFF',
                'border': 1,
            })
            for col_num, col_name in enumerate(balanco_df.columns):
                worksheet_bal.write(0, col_num, col_name, header_fmt_bal)
                max_len = max(
                    len(str(col_name)),
                    balanco_df[col_name].astype(str).map(len).max()
                )
                worksheet_bal.set_column(col_num, col_num, min(max_len + 2, 25))

    return buffer.getvalue()


def exportar_grafico(fig):
    """Converte uma matplotlib figure para bytes PNG.

    Args:
        fig: matplotlib.figure.Figure

    Returns:
        bytes da imagem PNG
    """
    buffer = io.BytesIO()
    fig.savefig(buffer, format='png', dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    buffer.seek(0)
    return buffer.getvalue()
