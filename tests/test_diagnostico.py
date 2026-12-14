import numpy as np

from alocacao import Campus, gerar_campus, resolver
from alocacao.diagnostico import blocos, explicar, recomendar


def campus_teto():
    # A (DE, 12 h) é a única apta a dois projetos remunerados de 6 h; B (DE, 10 h) está ociosa.
    return Campus(horas_livres=np.array([12.0, 10.0]), de=np.array([True, True]),
                  remunerado=np.array([True, True]), demanda=np.array([6.0, 6.0]),
                  aptidao=np.array([[1, 1], [0, 0]]), nomes_docentes=["A", "B"],
                  nomes_projetos=["P1 um", "P2 dois"])


def test_bloco_aponta_teto_e_folga():
    c = campus_teto()
    (b,) = blocos(c)
    assert abs(b.descoberta - 4.0) < 1e-9
    assert b.no_teto == [0] and b.sem_horas == []
    assert abs(b.folga_fora - 10.0) < 1e-9          # B tem 10 h mas não é apta


def test_recomendacao_capacitar_resolve():
    c = campus_teto()
    r = resolver(c)
    (a,) = recomendar(c, r)
    assert a.tipo == "capacitar" and a.pessoa == 1
    assert abs(a.ganho - 4.0) < 1e-9


def test_factivel_nao_tem_bloco():
    c = campus_teto()
    r = resolver(c, com_teto=False)
    assert r.factivel and blocos(c, com_teto=False) == [] and recomendar(c, r, com_teto=False) == []
    assert "Toda a demanda" in explicar(c, r, com_teto=False)[0]


def test_ganhos_sao_exatos():
    c = gerar_campus(48, 0.85, np.random.default_rng(5))
    r = resolver(c)
    soma = sum(b.descoberta for b in blocos(c))
    assert abs(soma - (r.demanda_total - r.atendida)) < 1e-6   # blocos cobrem toda a falta
    for a in recomendar(c, r):
        assert 0 < a.ganho <= soma + 1e-9
