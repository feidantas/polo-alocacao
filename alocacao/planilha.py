"""Leitura de uma planilha de equipe e projetos (formato do protótipo).

Aba "docentes": nome | horas_livres | de (sim/nao) | competencias
    competencias = códigos dos projetos separados por vírgula, ex.: "P01, P03"
Aba "projetos":  codigo | nome | demanda_horas_semanais | remunerado (sim/nao)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .fluxo import Resultado
from .instancias import Campus

SIM = {"sim", "s", "yes", "y", "1", "true", "verdadeiro", "x"}


def _sim(valor) -> bool:
    return str(valor).strip().lower() in SIM


def ler_planilha(caminho_ou_arquivo) -> Campus:
    abas = pd.read_excel(caminho_ou_arquivo, sheet_name=None)
    doc = abas["docentes"].dropna(how="all")
    proj = abas["projetos"].dropna(how="all")

    codigos = [str(c).strip() for c in proj["codigo"]]
    indice = {c: j for j, c in enumerate(codigos)}
    aptidao = np.zeros((len(doc), len(codigos)), dtype=int)
    for i, comp in enumerate(doc["competencias"].fillna("")):
        for c in str(comp).split(","):
            c = c.strip()
            if c:
                if c not in indice:
                    raise ValueError(f"Projeto '{c}' citado em competencias não existe na aba projetos.")
                aptidao[i, indice[c]] = 1

    return Campus(
        horas_livres=doc["horas_livres"].astype(float).to_numpy(),
        de=np.array([_sim(v) for v in doc["de"]]),
        remunerado=np.array([_sim(v) for v in proj["remunerado"]]),
        demanda=proj["demanda_horas_semanais"].astype(float).to_numpy(),
        aptidao=aptidao,
        nomes_docentes=[str(v) for v in doc["nome"]],
        nomes_projetos=[f"{c} {n}" for c, n in zip(codigos, proj["nome"])],
    )


def tabelas(campus: Campus, r: Resultado) -> dict[str, pd.DataFrame]:
    """Três tabelas para o gestor: alocação, situação dos projetos e das pessoas."""
    aloc = pd.DataFrame(r.alocacao, index=campus.nomes_docentes, columns=campus.nomes_projetos)
    aloc = aloc.loc[aloc.sum(axis=1) > 0, aloc.sum(axis=0) > 0].round(1)

    atendida = r.alocacao.sum(axis=0)
    projetos = pd.DataFrame({
        "projeto": campus.nomes_projetos,
        "remunerado": np.where(campus.remunerado, "sim", "não"),
        "demanda (h/sem)": campus.demanda.round(1),
        "atendida (h/sem)": atendida.round(1),
        "descoberta (h/sem)": (campus.demanda - atendida).clip(min=0).round(1),
        "pessoas aptas": campus.aptidao.sum(axis=0),
    }).sort_values("descoberta (h/sem)", ascending=False)

    usada = r.alocacao.sum(axis=1)
    pessoas = pd.DataFrame({
        "docente": campus.nomes_docentes,
        "DE": np.where(campus.de, "sim", "não"),
        "horas livres": campus.horas_livres.round(1),
        "alocadas": usada.round(1),
        "em remunerados": (r.alocacao[:, campus.remunerado].sum(axis=1)).round(1),
        "ocupação (%)": (100 * usada / np.maximum(campus.horas_livres, 1e-9)).round(0),
    }).sort_values("ocupação (%)", ascending=False)
    return {"alocacao": aloc, "projetos": projetos, "pessoas": pessoas}
