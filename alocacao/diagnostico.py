"""Diagnóstico da demanda descoberta: onde está o gargalo e o que resolve.

O fluxo máximo diz QUANTO falta. O corte mínimo diz POR QUÊ: depois do
fluxo máximo, um projeto com demanda descoberta só poderia receber mais
horas por um caminho de aumento, e não há nenhum. O conjunto B de nós
que ainda alcançam esse projeto no grafo residual é o "bloco travado":
as arestas que entram em B estão saturadas, e cada uma é uma regra que
está segurando a carteira. Cada pessoa apta a um projeto de B é
classificada pela primeira regra que a prende:

- sem horas livres (fonte -> docente saturada);
- no teto de 8 h em remunerados, se é DE (docente -> nó DE saturada);
- no limite de 8 h por projeto (docente -> projeto saturada).

Quem tem horas sobrando fica fora de B: falta-lhe competência para os
projetos travados (não há aresta).

As recomendações são calculadas de forma exata, resolvendo de novo o
fluxo máximo para cada ação candidata: capacitar uma pessoa em um projeto
descoberto (nova aresta de competência) ou liberar mais horas de quem
está esgotado no bloco travado.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field, replace

import networkx as nx
import numpy as np

from .fluxo import FONTE, SUMIDOURO, Resultado, montar_rede
from .instancias import MAX_POR_PROJETO, TETO_DE, Campus

TOL = 1e-6


def _h(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


@dataclass
class Bloco:
    """Um grupo de projetos descobertos que dividem as mesmas restrições."""

    projetos: list[int]                 # índices dos projetos descobertos
    descoberta: float                   # h/sem que faltam nesses projetos
    sem_horas: list[int]                # pessoas com horas livres esgotadas
    no_teto: list[int]                  # pessoas no teto de 8 h (DE)
    pares_no_limite: list[tuple[int, int]] = field(default_factory=list)  # (i, j) com 8 h
    folga_fora: float = 0.0             # h livres de quem não é apto a nenhum projeto do bloco


@dataclass
class Acao:
    tipo: str          # "capacitar" ou "liberar"
    pessoa: int
    projeto: int | None
    horas: float       # h/sem extras (liberar) ou 0 (capacitar)
    ganho: float       # h/sem de demanda a mais atendida


def _residual_alcanca(g: nx.DiGraph, fluxo: dict, alvos: set) -> set:
    """Nós que alcançam algum alvo no grafo residual (BFS reversa)."""
    # aresta residual u->v existe se cap(u,v) - f(u,v) > 0 ou f(v,u) > 0
    entra: dict = {}
    for u, v, d in g.edges(data=True):
        f = fluxo[u][v]
        if d["capacity"] - f > TOL:
            entra.setdefault(v, []).append(u)
        if f > TOL:
            entra.setdefault(u, []).append(v)
    vistos, fila = set(alvos), deque(alvos)
    while fila:
        v = fila.popleft()
        for u in entra.get(v, ()):
            if u not in vistos:
                vistos.add(u)
                fila.append(u)
    return vistos


def r_aloc(fluxo: dict, i: int, j: int) -> float:
    """Horas de i no projeto j (pelo nó do docente ou pelo nó DE)."""
    return fluxo[("d", i)].get(("p", j), 0.0) + fluxo.get(("de", i), {}).get(("p", j), 0.0)


def blocos(campus: Campus, com_teto: bool = True) -> list[Bloco]:
    g = montar_rede(campus, com_teto)
    _, fluxo = nx.maximum_flow(g, FONTE, SUMIDOURO)
    atendida = np.array([fluxo[("p", j)][SUMIDOURO] for j in range(campus.m)])
    falta = campus.demanda - atendida
    descobertos = [j for j in range(campus.m) if falta[j] > TOL]

    # Um bloco por componente: projetos cujo conjunto B se sobrepõe.
    alc = {j: _residual_alcanca(g, fluxo, {("p", j)}) for j in descobertos}
    grupos: list[tuple[list[int], set]] = []
    for j in descobertos:
        for grupo in grupos:
            if grupo[1] & alc[j]:
                grupo[0].append(j)
                grupo[1].update(alc[j])
                break
        else:
            grupos.append(([j], set(alc[j])))

    usadas = np.array([sum(fluxo[("d", i)].values()) for i in range(campus.n)])
    em_rem = np.array([fluxo[("d", i)].get(("de", i), 0.0) for i in range(campus.n)])
    saida = []
    for projs, B in grupos:
        pb = [j for j in range(campus.m) if ("p", j) in B]      # projetos do bloco travado
        envolvidos = [i for i in range(campus.n)
                      if ("d", i) in B or ("de", i) in B or campus.aptidao[i, pb].any()]
        sem_horas, no_teto, pares = [], [], []
        for i in envolvidos:
            if usadas[i] >= campus.horas_livres[i] - TOL:
                sem_horas.append(i)
            elif (com_teto and campus.de[i] and em_rem[i] >= TETO_DE - TOL
                  and campus.aptidao[i, pb][campus.remunerado[pb]].any()):
                no_teto.append(i)
            else:
                pares += [(i, j) for j in pb if campus.aptidao[i, j] and r_aloc(fluxo, i, j) >= MAX_POR_PROJETO - TOL]
        livres = campus.horas_livres - usadas
        fora = [i for i in range(campus.n) if not campus.aptidao[i, projs].any()]
        saida.append(Bloco(
            projetos=projs,
            descoberta=float(falta[projs].sum()),
            sem_horas=sem_horas,
            no_teto=no_teto,
            pares_no_limite=pares,
            folga_fora=float(livres[fora].clip(min=0).sum()),
        ))
    return saida


def recomendar(campus: Campus, r: Resultado, com_teto: bool = True, horas_extra: float = 4.0,
               maximo: int = 5) -> list[Acao]:
    """Ações que mais aumentam a demanda atendida, cada uma testada sozinha."""
    from .fluxo import resolver

    if r.factivel:
        return []
    atendida = r.alocacao.sum(axis=0)
    descobertos = [j for j in range(campus.m) if campus.demanda[j] - atendida[j] > TOL]
    acoes: list[Acao] = []

    for j in descobertos:
        for i in range(campus.n):
            if campus.aptidao[i, j]:
                continue
            apt = campus.aptidao.copy()
            apt[i, j] = 1
            ganho = resolver(replace(campus, aptidao=apt), com_teto).atendida - r.atendida
            if ganho > TOL:
                acoes.append(Acao("capacitar", i, j, 0.0, ganho))

    travados = {i for b in blocos(campus, com_teto) for i in b.sem_horas}
    for i in sorted(travados):
        horas = campus.horas_livres.copy()
        horas[i] += horas_extra
        ganho = resolver(replace(campus, horas_livres=horas), com_teto).atendida - r.atendida
        if ganho > TOL:
            acoes.append(Acao("liberar", i, None, horas_extra, ganho))

    # Maior ganho primeiro; em empate, capacitar antes de liberar horas e,
    # depois, quem tem mais horas livres (ordem estável, igual à versão web).
    acoes.sort(key=lambda a: (-round(a.ganho, 6), a.tipo != "capacitar", -campus.horas_livres[a.pessoa], a.pessoa))
    # Uma ação por pessoa, para a lista mostrar alternativas diferentes.
    vistas, saida = set(), []
    for a in acoes:
        if a.pessoa not in vistas:
            vistas.add(a.pessoa)
            saida.append(a)
    return saida[:maximo]


def explicar(campus: Campus, r: Resultado, com_teto: bool = True) -> list[str]:
    """Frases curtas, em português, para o gestor."""
    if r.factivel:
        return ["Toda a demanda é coberta: nenhuma regra está travando a carteira."]
    nd, cod = campus.nomes_docentes, [p.split(" ")[0] for p in campus.nomes_projetos]
    juntar = lambda xs: ", ".join(xs[:-1]) + " e " + xs[-1] if len(xs) > 1 else (xs[0] if xs else "")
    frases = []
    for b in blocos(campus, com_teto):
        partes = []
        if b.sem_horas:
            partes.append(f"sem horas livres: {juntar([nd[i] for i in b.sem_horas])}")
        if b.no_teto:
            partes.append(f"no teto de {TETO_DE} h em remunerados: {juntar([nd[i] for i in b.no_teto])}")
        if b.pares_no_limite:
            partes.append("no limite de 8 h por projeto: " + juntar([f"{nd[i]} em {cod[j]}" for i, j in b.pares_no_limite]))
        txt = f"{juntar([cod[j] for j in b.projetos])}: faltam {_h(b.descoberta)} h/sem. Travam: " + "; ".join(partes) + "."
        if b.folga_fora > TOL:
            txt += f" Há {_h(b.folga_fora)} h livres em pessoas sem competência para esses projetos."
        frases.append(txt)
    return frases
