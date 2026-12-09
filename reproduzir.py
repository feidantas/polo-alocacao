"""Reproduz os resultados preliminares da Seção 3.3 do projeto.

Uso:  python reproduzir.py
Gera resultados/figura1_tamanho.csv, resultados/figura2_teto.csv e os PNGs.
Sementes fixas: rodar de novo dá exatamente os mesmos números.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from alocacao.experimentos import varrer_tamanho, varrer_teto  # noqa: E402

PASTA = Path(__file__).with_name("resultados")


def figura1(df):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
    for n, g in df.groupby("n"):
        a1.plot(g.alpha, 100 * g.p_fact, "o-", ms=3, label=f"{n} docentes")
        a2.plot(g.alpha, g.u_pct, "o-", ms=3, label=f"{n} docentes")
    a1.set(xlabel="ocupação α", ylabel="chance de cobrir 100% da demanda (%)")
    a2.set(xlabel="ocupação α", ylabel="demanda não atendida u (%)")
    for a in (a1, a2):
        a.axvline(0.8, ls="--", c="gray", lw=0.8)
        a.grid(alpha=0.3)
    a1.legend()
    fig.tight_layout()
    return fig


def figura2(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    for cond, g in df.groupby("condicao"):
        ax.errorbar(g.alpha, g.u_pct, yerr=1.96 * g.u_ep_pct, fmt="o-", ms=4, capsize=2, label=cond)
    ax.set(xlabel="ocupação α", ylabel="demanda não atendida u (%)",
           title="192 docentes, todos em DE (IFMG: 99,8%); remunerados com 60% da demanda")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    PASTA.mkdir(exist_ok=True)
    d1 = varrer_tamanho()
    d1.to_csv(PASTA / "figura1_tamanho.csv", index=False)
    figura1(d1).savefig(PASTA / "figura1_tamanho.png", dpi=150)
    d2 = varrer_teto()
    d2.to_csv(PASTA / "figura2_teto.csv", index=False)
    figura2(d2).savefig(PASTA / "figura2_teto.png", dpi=150)
    print(d2.pivot(index="alpha", columns="condicao", values="u_pct").round(2))
