"""Geração de campi sintéticos.

Cada campus tem n docentes e m = n/3 projetos. As regras seguem a versão
mínima descrita na Seção 3.3 do projeto:

- horas livres do docente i: C_i = 40 - regência - gestão - preparo,
  com regência entre 14 e 18 h (Res. CONSUP/IFMG 36/2021), gestão entre
  0 e 6 h e 6 h de preparo de aulas;
- cada docente é apto, em média, a 3 projetos (competência s_ij = 1);
- cada docente dedica no máximo 8 h semanais a cada projeto;
- metade dos projetos é remunerada (art. 21, XII, Lei 12.772/2012);
- todos os docentes estão em dedicação exclusiva (DE), como 99,8% dos
  docentes EBTT do IFMG (frac_de=1.0; sensibilidade_de.py varia isso) e,
  com o teto ligado, somam no máximo 8 h semanais em projetos remunerados
  (416 h/ano / 52);
- a demanda total é alpha vezes a soma das horas livres.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

JORNADA = 40          # horas semanais do regime de 40 h
PREPARO = 6           # horas semanais de preparo de aulas
TETO_DE = 8           # 416 h anuais / 52 semanas = 8 h semanais (art. 21, § 4º)
MAX_POR_PROJETO = 8   # horas semanais máximas de um docente em um projeto


@dataclass
class Campus:
    """Uma instância do problema: quem pode trabalhar em quê e quanto."""

    horas_livres: np.ndarray      # C_i, horas semanais livres de cada docente
    de: np.ndarray                # True se o docente está em DE
    remunerado: np.ndarray        # True se o projeto é remunerado (art. 21, XII)
    demanda: np.ndarray           # D_j, horas semanais que cada projeto pede
    aptidao: np.ndarray           # matriz n x m com s_ij em {0, 1}
    nomes_docentes: list[str] = field(default_factory=list)
    nomes_projetos: list[str] = field(default_factory=list)

    @property
    def n(self) -> int:
        return len(self.horas_livres)

    @property
    def m(self) -> int:
        return len(self.demanda)

    @property
    def alpha(self) -> float:
        """Ocupação: horas demandadas / horas livres."""
        return float(self.demanda.sum() / self.horas_livres.sum())


def gerar_campus(
    n: int,
    alpha: float,
    rng: np.random.Generator,
    aptidoes_medias: float = 3.0,
    frac_de: float = 1.0,
    frac_remunerados: float = 0.5,
    peso_remunerados: float = 0.5,
) -> Campus:
    """Sorteia um campus sintético com n docentes e ocupação alpha.

    peso_remunerados é a fração da demanda total que cai nos projetos
    remunerados (0,5 = proporcional ao número de projetos; o experimento
    do teto usa 0,6).
    """
    m = max(1, n // 3)

    # Horas livres de cada docente após regência, gestão e preparo.
    regencia = rng.integers(14, 19, size=n)       # 14 a 18 h
    gestao = rng.integers(0, 7, size=n)           # 0 a 6 h
    horas_livres = (JORNADA - regencia - gestao - PREPARO).astype(float)

    de = rng.random(n) < frac_de
    remunerado = np.zeros(m, dtype=bool)
    remunerado[rng.permutation(m)[: int(round(frac_remunerados * m))]] = True

    # Competências: cada par (docente, projeto) é compatível com
    # probabilidade aptidoes_medias / m, então cada docente é apto a
    # cerca de 3 projetos. Alguns projetos ficam com poucos aptos:
    # é esse o gargalo que faz a factibilidade cair em campi grandes.
    p = min(1.0, aptidoes_medias / m)
    aptidao = (rng.random((n, m)) < p).astype(int)

    # Demanda: o total é alpha * soma(C_i); a divisão entre projetos tem
    # flutuação moderada (gama de forma 5) e respeita peso_remunerados.
    total = alpha * horas_livres.sum()
    pesos = rng.gamma(5.0, 1.0, size=m)
    demanda = np.zeros(m)
    for grupo, fracao in ((remunerado, peso_remunerados), (~remunerado, 1 - peso_remunerados)):
        if grupo.any():
            demanda[grupo] = total * fracao * pesos[grupo] / pesos[grupo].sum()

    return Campus(
        horas_livres=horas_livres,
        de=de,
        remunerado=remunerado,
        demanda=demanda,
        aptidao=aptidao,
        nomes_docentes=[f"D{i+1:03d}" for i in range(n)],
        nomes_projetos=[f"P{j+1:03d}" for j in range(m)],
    )
