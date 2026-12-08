"""Experimentos da Seção 3.3: transição de factibilidade e efeito do teto."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .fluxo import resolver
from .instancias import gerar_campus

ALPHAS = np.round(np.arange(0.10, 1.0001, 0.05), 2)   # 19 valores de alpha
TAMANHOS = (48, 96, 192, 384)
INSTANCIAS = 30


def varrer_tamanho(tamanhos=TAMANHOS, alphas=ALPHAS, instancias=INSTANCIAS, semente=2026) -> pd.DataFrame:
    """Figura 1: P_fact(alpha) e u(alpha) para vários tamanhos de campus."""
    rng = np.random.default_rng(semente)
    linhas = []
    for n in tamanhos:
        for a in alphas:
            us, fs = [], []
            for _ in range(instancias):
                r = resolver(gerar_campus(n, a, rng), com_teto=True)
                us.append(r.u)
                fs.append(r.factivel)
            linhas.append({"n": n, "alpha": a, "p_fact": np.mean(fs), "u_pct": 100 * np.mean(us),
                           "u_ep_pct": 100 * np.std(us, ddof=1) / np.sqrt(instancias)})
    return pd.DataFrame(linhas)


def varrer_teto(n=192, alphas=None, instancias=INSTANCIAS, semente=2027, peso_remunerados=0.6) -> pd.DataFrame:
    """Figura 2: u(alpha) com e sem o teto de 8 h semanais para docentes em DE.

    As duas condições usam exatamente os mesmos campi (comparação pareada).
    """
    if alphas is None:
        alphas = np.round(np.arange(0.50, 1.0001, 0.05), 2)
    rng = np.random.default_rng(semente)
    linhas = []
    for a in alphas:
        com, sem = [], []
        for _ in range(instancias):
            c = gerar_campus(n, a, rng, peso_remunerados=peso_remunerados)
            com.append(resolver(c, com_teto=True).u)
            sem.append(resolver(c, com_teto=False).u)
        for cond, us in (("com teto", com), ("sem teto", sem)):
            linhas.append({"condicao": cond, "alpha": a, "u_pct": 100 * np.mean(us),
                           "u_ep_pct": 100 * np.std(us, ddof=1) / np.sqrt(instancias)})
    return pd.DataFrame(linhas)
