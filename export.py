"""
export.py - CSV, Excel and PNG exports.
"""

import io

import pandas as pd


def exportar_csv(tanques) -> bytes:
    """One table with every titration step of every tank."""
    partes = []
    for i, r in enumerate(tanques, start=1):
        df = r.df.copy()
        df.insert(0, 'Tanque', i)
        df.insert(1, 'Protegido', r.alvo)
        df['Parada'] = r.motivo
        partes.append(df)
    return pd.concat(partes).to_csv(index=False).encode('utf-8-sig')


def exportar_excel(tanques, balanco_df, balanco_global_df) -> bytes:
    """Workbook with one sheet per tank plus stage and overall balances."""
    abas = [(f'Tanque {i} - {r.alvo}'[:31], r.df) for i, r in enumerate(tanques, start=1)]
    abas += [('Balanço por estágio', balanco_df), ('Balanço global', balanco_global_df)]
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
        fmt = writer.book.add_format({'bold': True, 'bg_color': '#2D3748',
                                      'font_color': '#FFFFFF', 'border': 1})
        for nome, df in abas:
            df.to_excel(writer, sheet_name=nome, index=False)
            ws = writer.sheets[nome]
            for c, col in enumerate(df.columns):
                ws.write(0, c, col, fmt)
                largura = max(len(str(col)), df[col].astype(str).map(len).max())
                ws.set_column(c, c, min(largura + 2, 25))
    return buffer.getvalue()


def exportar_grafico(fig) -> bytes:
    """Render a matplotlib figure to PNG."""
    buffer = io.BytesIO()
    fig.savefig(buffer, format='png', dpi=150, bbox_inches='tight', facecolor='white')
    return buffer.getvalue()
