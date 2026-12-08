import numpy as np

from alocacao import Campus, gerar_campus, resolver


def campus_pequeno(de=True):
    # 1 docente com 12 h livres, apto a 2 projetos remunerados de 6 h cada.
    return Campus(horas_livres=np.array([12.0]), de=np.array([de]), remunerado=np.array([True, True]),
                  demanda=np.array([6.0, 6.0]), aptidao=np.array([[1, 1]]))


def test_teto_limita_docente_em_de():
    r = resolver(campus_pequeno(de=True), com_teto=True)
    assert abs(r.atendida - 8.0) < 1e-9          # teto de 8 h em remunerados
    assert abs(r.u - 4 / 12) < 1e-9


def test_sem_teto_atende_tudo():
    assert resolver(campus_pequeno(de=True), com_teto=False).factivel
    assert resolver(campus_pequeno(de=False), com_teto=True).factivel


def test_alocacao_respeita_restricoes():
    rng = np.random.default_rng(0)
    c = gerar_campus(96, 0.8, rng)
    r = resolver(c)
    a = r.alocacao
    assert (a <= 8 + 1e-9).all()                                   # 8 h por projeto
    assert (a.sum(axis=1) <= c.horas_livres + 1e-9).all()          # capacidade
    assert (a.sum(axis=0) <= c.demanda + 1e-9).all()               # não passa da demanda
    assert (a[c.aptidao == 0] == 0).all()                          # só onde há competência
    assert (a[c.de][:, c.remunerado].sum(axis=1) <= 8 + 1e-9).all()  # teto DE
    assert abs(a.sum() - r.atendida) < 1e-6


def test_alpha_da_instancia():
    c = gerar_campus(48, 0.7, np.random.default_rng(1))
    assert abs(c.alpha - 0.7) < 1e-9
