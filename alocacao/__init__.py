"""Alocação ótima de horas de equipes em projetos de PD&I (Polo de Inovação IFMG).

Módulos:
- instancias: gera campi sintéticos com regras da Res. CONSUP/IFMG 36/2021.
- fluxo: resolve a versão mínima do problema por fluxo máximo (ótimo exato).
- experimentos: varre a ocupação alpha e mede P_fact(alpha) e u(alpha).
- diagnostico: explica a demanda descoberta (corte mínimo) e recomenda ações.
- planilha: lê uma planilha real (ou fictícia) de equipe e projetos.
"""
from .instancias import Campus, gerar_campus
from .fluxo import Resultado, resolver

__all__ = ["Campus", "gerar_campus", "Resultado", "resolver"]
