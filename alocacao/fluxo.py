"""Ótimo exato da versão mínima por fluxo máximo em rede.

Rede (da esquerda para a direita):

    fonte --C_i--> docente i --8 h--> projeto j --D_j--> sumidouro

Para um docente em DE, as arestas para projetos remunerados passam antes
por um nó intermediário com capacidade TETO_DE (8 h semanais), que impõe
o teto de 416 h anuais do art. 21, § 4º, da Lei 12.772/2012.

O valor do fluxo máximo é o total de horas que podem ser atendidas. Pelo
teorema do fluxo máximo / corte mínimo, nenhuma alocação atende mais do
que isso. Se o fluxo for igual à demanda total, a carteira é factível.
Com capacidades inteiras, existe uma solução ótima com horas inteiras.
"""
from __future__ import annotations

from dataclasses import dataclass

import networkx as nx
import numpy as np

from .instancias import MAX_POR_PROJETO, TETO_DE, Campus

FONTE, SUMIDOURO = "fonte", "sumidouro"


@dataclass
class Resultado:
    atendida: float              # horas semanais atendidas (valor do fluxo)
    demanda_total: float         # soma de D_j
    alocacao: np.ndarray         # matriz n x m: horas de i no projeto j

    @property
    def u(self) -> float:
        """Fração da demanda não atendida."""
        if self.demanda_total == 0:
            return 0.0
        return max(0.0, 1.0 - self.atendida / self.demanda_total)

    @property
    def factivel(self) -> bool:
        return self.u < 1e-9


def montar_rede(campus: Campus, com_teto: bool = True) -> nx.DiGraph:
    g = nx.DiGraph()
    for i in range(campus.n):
        g.add_edge(FONTE, ("d", i), capacity=float(campus.horas_livres[i]))
        usa_teto = com_teto and bool(campus.de[i])
        if usa_teto:
            g.add_edge(("d", i), ("de", i), capacity=float(TETO_DE))
        for j in np.flatnonzero(campus.aptidao[i]):
            origem = ("de", i) if (usa_teto and campus.remunerado[j]) else ("d", i)
            g.add_edge(origem, ("p", int(j)), capacity=float(MAX_POR_PROJETO))
    for j in range(campus.m):
        g.add_edge(("p", j), SUMIDOURO, capacity=float(campus.demanda[j]))
    return g


def resolver(campus: Campus, com_teto: bool = True) -> Resultado:
    g = montar_rede(campus, com_teto)
    valor, fluxo = nx.maximum_flow(g, FONTE, SUMIDOURO)

    alocacao = np.zeros((campus.n, campus.m))
    for i in range(campus.n):
        for no in (("d", i), ("de", i)):
            for destino, horas in fluxo.get(no, {}).items():
                if isinstance(destino, tuple) and destino[0] == "p":
                    alocacao[i, destino[1]] += horas
    return Resultado(atendida=float(valor), demanda_total=float(campus.demanda.sum()), alocacao=alocacao)
