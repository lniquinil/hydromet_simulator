"""presets.py - Illustrative feed compositions (mmol per kg of water).

Not taken from a specific plant or paper. Species missing from a preset are off.
"""

COMPOSITION_PRESETS = {
    'amd': {'pH': 2.0, 'temp': 25.0, 'quimica': {
        'Fe(3)': 15.0, 'Al': 8.0, 'Mn(2)': 2.5, 'Zn': 1.5, 'S(6)': 80.0}},
    'laterite': {'pH': 1.5, 'temp': 40.0, 'quimica': {
        'Fe(3)': 5.0, 'Al': 3.0, 'Mn(2)': 4.0, 'Mg': 12.0, 'S(6)': 60.0}},
    'lithium': {'pH': 7.0, 'temp': 25.0, 'quimica': {
        'Mg': 30.0, 'Ca': 10.0, 'S(6)': 20.0}},
}
