# Guia de estudo do código

Este guia serve para você conseguir explicar cada linha do código na arguição. Siga a ordem e faça os exercícios: cada um leva de 5 a 15 minutos e mostra se você entendeu de fato.

## 0. Preparação (15 min)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python reproduzir.py          # cerca de 1 minuto
streamlit run prototipo/app.py
```

## 1. `alocacao/instancias.py`: o que é um campus

**Constantes (linhas do topo).**
- `JORNADA = 40`, `PREPARO = 6`: regime de 40 h e preparo de aulas.
- `TETO_DE = 8`: o § 4º do art. 21 da Lei 12.772/2012 limita a 416 h anuais. 416 ÷ 52 semanas = 8 h semanais.
- `MAX_POR_PROJETO = 8`: ninguém dedica mais de 8 h semanais a um mesmo projeto. É uma hipótese de modelagem, não uma norma; diga isso se perguntarem.

**`Campus`** guarda a instância inteira:
- `horas_livres` é o C_i;
- `de` diz quem está em DE;
- `remunerado` diz quais projetos se enquadram no inciso XII;
- `demanda` é o D_j;
- `aptidao` é a matriz s_ij.

A propriedade `alpha` é a ocupação: soma de D_j dividida pela soma de C_i.

**`gerar_campus`**, passo a passo:
1. `m = n // 3`: um projeto para cada três docentes.
2. `regencia` é sorteada entre 14 e 18 e `gestao` entre 0 e 6. `rng.integers(14, 19)` exclui o 19. Então C_i fica entre 40 − 18 − 6 − 6 = 10 h e 40 − 14 − 0 − 6 = 20 h.
3. `de = rng.random(n) < frac_de` marca cada docente como DE com probabilidade `frac_de`; o padrão é 1,0, porque 99,8% dos docentes do IFMG estão em DE (Portal da Transparência, set/2026).
4. Exatamente metade dos projetos é sorteada como remunerada.
5. **Competências:** cada par (i, j) é apto com probabilidade p = 3/m. O número de aptos por projeto segue uma binomial(n, 3/m), com média 9. Como há m projetos, o mínimo entre eles cai quando m cresce: é a estatística de extremos que explica por que campi grandes deixam de ser factíveis mais cedo.
6. **Demanda:** o total é α·ΣC_i. A divisão entre projetos usa pesos sorteados de uma gama de forma 5 (coeficiente de variação 1/√5 ≈ 0,45). `peso_remunerados` define que fração do total vai para os remunerados: 0,5 por padrão e 0,6 no experimento do teto.

**Exercício 1.** Calcule à mão a média de C_i. Regência média 16, gestão média 3, logo C médio = 40 − 16 − 3 − 6 = 15 h. Confira com `gerar_campus(1000, 0.5, np.random.default_rng(0)).horas_livres.mean()`.

## 2. `alocacao/fluxo.py`: por que o fluxo máximo dá o ótimo exato

**A rede:**
- `fonte → ("d", i)` com capacidade C_i: ninguém trabalha mais que suas horas livres.
- `("d", i) → ("de", i)` com capacidade 8, só para docentes em DE: o teto.
- `("d" ou "de", i) → ("p", j)` com capacidade 8, só onde s_ij = 1: a competência e o máximo por projeto. A aresta sai de `("de", i)` quando o docente está em DE **e** o projeto é remunerado. Assim, todas as horas em remunerados passam pelo gargalo de 8 h.
- `("p", j) → sumidouro` com capacidade D_j: não se aloca mais do que o projeto pede.

**Por que é exato.** Cada fluxo viável na rede é uma alocação que respeita todas as regras, e o contrário também vale. Logo, o fluxo máximo é a alocação que atende o maior número de horas. O teorema do fluxo máximo e corte mínimo (Ford–Fulkerson) garante que o algoritmo chega a esse ótimo, e o corte mínimo aponta o gargalo. Com capacidades inteiras, existe um ótimo inteiro (integralidade).

**`resolver`:**
- `nx.maximum_flow` devolve o valor e o fluxo em cada aresta (algoritmo preflow-push, polinomial).
- O laço soma o fluxo de `("d", i)` e de `("de", i)` para cada projeto e monta a matriz de alocação x_ij.

**`Resultado`:** `u = 1 − atendida/demanda_total`. A carteira é factível quando u ≈ 0 (tolerância de 1e-9 por causa de ponto flutuante).

**Exercício 2.** Leia `tests/test_fluxo.py::test_teto_limita_docente_em_de`. São 12 h livres, 2 projetos remunerados de 6 h e o docente está em DE. Preveja quanto é atendido antes de rodar: o teto deixa passar só 8 h, então u = 4/12.

**Exercício 3.** Diga por que este modelo **não** tem coordenação obrigatória nem equidade. Resposta: as duas regras exigem variáveis binárias (y_ij, c_ij) ou termos quadráticos, e isso quebra a estrutura de rede. O problema passa a ser NP-difícil, e é aí que entram o MILP e o Monte Carlo do projeto.

## 3. `alocacao/experimentos.py`: as figuras

- `ALPHAS` vai de 0,10 a 1,00 em passos de 0,05, totalizando 19 valores.
- `varrer_tamanho` roda 30 campi para cada (n, α) e registra a fração factível (`p_fact`), a média de u e o erro-padrão.
- `varrer_teto` usa os **mesmos** campi com e sem teto (comparação pareada). Assim, a diferença entre as curvas vem só do teto, não do sorteio.
- As sementes são fixas (2026 e 2027), por isso qualquer pessoa obtém os mesmos números.

**Exercício 4.** Troque `aptidoes_medias` para 5 em `gerar_campus` e rode só a Figura 1 com n = 48 e 192. Preveja antes: com mais aptos por projeto, o gargalo some e P_fact cai mais tarde.

**Exercício 5.** Troque `peso_remunerados` para 0,5 em `varrer_teto` e veja o efeito do teto diminuir. Com isso você responde à pergunta "o efeito depende da hipótese?": sim, depende de quanto da demanda está nos projetos remunerados, e calibrar isso com os dados do Polo é um objetivo do projeto.

## 4. `alocacao/planilha.py` e `prototipo/app.py`

- A planilha tem duas abas. Em `docentes`, a coluna `competencias` lista os códigos de projeto.
- `tabelas` produz três visões para o gestor:
  - a alocação;
  - os projetos ordenados pela demanda descoberta;
  - as pessoas ordenadas pela ocupação.
- No protótipo, o controle "multiplicar a demanda" faz o cenário "e se entrar um contrato novo?".

**Exercício 6 (o mais importante, para a apresentação).** Abra o protótipo com o exemplo e mostre o seguinte:
1. Com o teto ligado: α = 74% e u = 8,3%, com o P06 descoberto em 8 h.
2. Desligue o teto: u = 0.
3. Volte o teto e aumente a demanda para 1,1 e veja quais projetos estouram.

Conte isso em 60 segundos.

## 5. Perguntas que a banca pode fazer sobre o código

| Pergunta | Resposta curta |
| --- | --- |
| Por que fluxo, se o projeto fala em MILP e Monte Carlo? | O fluxo dá o ótimo exato da versão mínima e serve de referência. As regras completas quebram a estrutura de rede. |
| Os dados são reais? | Não. São campi sintéticos com parâmetros da Res. 36/2021. Calibrar com os registros do Polo é o objetivo da etapa E5. |
| 30 instâncias bastam? | Para as médias, sim: o erro-padrão aparece nas tabelas, e a diferença pareada com e sem teto em α = 0,85 é de 3,0 ± 0,3 pontos percentuais (cerca de 11 erros-padrão). Para P_fact a curva ainda é ruidosa, e o projeto prevê mais instâncias. |
| Por que u é intensivo? | A falta é local, causada por projetos com poucos aptos. Ela cresce na mesma proporção que a demanda total, como a densidade de defeitos em um material. |
| Quanto tempo leva? | Cerca de 1 minuto para as duas figuras em um notebook comum. |
