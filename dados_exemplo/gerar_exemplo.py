"""Gera dados_exemplo/equipe_ficticia.xlsx: equipe e carteira FICTÍCIAS para demonstração."""
from pathlib import Path

import pandas as pd

docentes = [
    # nome, horas livres, DE, competências
    ("Ana (Formiga)", 14, "sim", "P01, P02"),
    ("Bruno (Formiga)", 10, "sim", "P01, P05"),
    ("Carla (Bambuí)", 16, "sim", "P02, P03"),
    ("Diego (Bambuí)", 12, "sim", "P03"),
    ("Elisa (Ouro Preto)", 18, "sim", "P04, P06"),
    ("Fábio (Ouro Preto)", 8, "sim", "P04"),
    ("Gabriela (S. J. Evangelista)", 14, "sim", "P05, P06"),
    ("Hugo (Ipatinga)", 12, "sim", "P02, P06"),
    ("Íris (Betim)", 16, "sim", "P01, P03, P04"),
    ("João (Governador Valadares)", 10, "sim", "P05"),
]
projetos = [
    ("P01", "Visão computacional embarcada", 22, "sim"),
    ("P02", "Bateria e gestão térmica", 16, "sim"),
    ("P03", "Telemetria veicular", 12, "não"),
    ("P04", "Gêmeo digital de linha", 14, "sim"),
    ("P05", "Sensor de pneus", 12, "não"),
    ("P06", "Algoritmo de roteirização", 20, "sim"),
]
saida = Path(__file__).with_name("equipe_ficticia.xlsx")
with pd.ExcelWriter(saida) as w:
    pd.DataFrame(docentes, columns=["nome", "horas_livres", "de", "competencias"]).to_excel(w, sheet_name="docentes", index=False)
    pd.DataFrame(projetos, columns=["codigo", "nome", "demanda_horas_semanais", "remunerado"]).to_excel(w, sheet_name="projetos", index=False)
print(saida)
