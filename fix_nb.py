# Утиліта для програмного редагування src/notebooks/analysis.ipynb.
# Використовується коли потрібно масово замінити рядок у всіх code-клітинках ноутбука
# без ручного відкриття Jupyter — наприклад, виправити API-виклик або перейменувати змінну.
# Запуск: python fix_nb.py (з директорії root/)

import json

with open('src/notebooks/analysis.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        cell['source'] = [
            line.replace("anomaly_date.date()", "anomaly_date")
            for line in cell['source']
        ]

with open('src/notebooks/analysis.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

print('done')
