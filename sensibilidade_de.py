"""Sensibilidade do efeito do teto à fração de docentes em DE (192 docentes, alpha = 0,85, 30 campi pareados).

O Relatório de Gestão 2024 do IFMG não informa a fração em DE; a Figura 2 usa 100% em DE (IFMG: 99,8% em set/2026, Portal da Transparência).
Rodar: python sensibilidade_de.py
"""
import numpy as np

from alocacao import resolver
from alocacao.instancias import gerar_campus

for frac_de in (0.6, 0.75, 0.9, 1.0):
    rng = np.random.default_rng(2027)
    d = []
    for _ in range(30):
        c = gerar_campus(192, 0.85, rng, peso_remunerados=0.6, frac_de=frac_de)
        d.append(100 * (resolver(c, com_teto=True).u - resolver(c, com_teto=False).u))
    d = np.array(d)
    print(f"DE = {frac_de:.0%}: teto aumenta u em {d.mean():.1f} ± {d.std(ddof=1) / np.sqrt(len(d)):.1f} pontos percentuais")
