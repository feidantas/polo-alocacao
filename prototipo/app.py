"""Protótipo: planilha de equipe e projetos -> alocação ótima, alpha e demanda descoberta.

Rodar:  streamlit run prototipo/app.py
"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from alocacao import resolver  # noqa: E402
from alocacao.diagnostico import explicar, recomendar  # noqa: E402
from alocacao.planilha import ler_planilha, tabelas  # noqa: E402

def pct(x):
    return f"{100 * x:.1f}%".replace(".", ",")


EXEMPLO = Path(__file__).resolve().parents[1] / "dados_exemplo" / "equipe_ficticia.xlsx"

st.set_page_config(page_title="Alocação de horas – Polo de Inovação IFMG", layout="wide")
st.title("Alocação ótima de horas em projetos de PD&I")
st.caption("Protótipo do projeto de Professor Visitante (Edital 1225/2026). Dados de exemplo fictícios.")

arquivo = st.sidebar.file_uploader("Planilha (.xlsx) com abas 'docentes' e 'projetos'", type="xlsx")
com_teto = st.sidebar.checkbox("Aplicar teto de 8 h/semana em projetos remunerados para docentes em DE "
                               "(Lei 12.772/2012, art. 21, § 4º)", value=True)
fator = st.sidebar.slider("Cenário: multiplicar a demanda de todos os projetos por", 0.5, 1.5, 1.0, 0.05)

campus = ler_planilha(arquivo if arquivo else EXEMPLO)
campus.demanda = campus.demanda * fator
r = resolver(campus, com_teto=com_teto)

c1, c2, c3 = st.columns(3)
c1.metric("Ocupação α (demanda ÷ horas livres)", f"{100 * campus.alpha:.0f}%")
c2.metric("Demanda descoberta u", pct(r.u), help="Fração das horas pedidas que nenhuma alocação consegue atender.")
c3.metric("Carteira factível?", "sim" if r.factivel else "não")

if not r.factivel and campus.alpha < 1:
    st.warning(f"Sobram {100 * (1 - campus.alpha):.0f}% das horas livres, mas ainda falta cobrir {pct(r.u)} da demanda: "
               "falta competência ou horas no lugar certo, não horas no total.")

st.subheader("Por que falta e o que resolve")
for frase in explicar(campus, r, com_teto):
    st.markdown(f"- {frase}")
acoes = recomendar(campus, r, com_teto)
if acoes:
    st.markdown("**Ações que mais recuperam demanda** (cada uma testada sozinha, com o ótimo recalculado):")
    for a in acoes:
        quem = campus.nomes_docentes[a.pessoa]
        if a.tipo == "capacitar":
            o_que = f"Capacitar ou incluir **{quem}** em {campus.nomes_projetos[a.projeto]}"
        else:
            o_que = f"Liberar mais {a.horas:.0f} h/sem de **{quem}** (ex.: menos gestão no campus)"
        st.markdown(f"- {o_que}: +{f'{a.ganho:.1f}'.replace('.', ',')} h/sem atendidas")

t = tabelas(campus, r)
st.subheader("Projetos (os com demanda descoberta aparecem primeiro)")
st.dataframe(t["projetos"], hide_index=True, width="stretch")
st.subheader("Alocação ótima (horas semanais)")
st.dataframe(t["alocacao"], width="stretch")
st.subheader("Pessoas")
st.dataframe(t["pessoas"], hide_index=True, width="stretch")

st.download_button("Baixar alocação (.csv)", t["alocacao"].to_csv().encode("utf-8-sig"), "alocacao.csv", "text/csv")
