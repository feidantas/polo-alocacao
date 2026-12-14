# Alocação ótima de horas de equipes em projetos de PD&I

Repositório: https://github.com/feidantas/polo-alocacao

Código do projeto **"Física estatística aplicada à alocação ótima de horas de equipes em projetos de PD&I do Polo de Inovação IFMG"**, proposto por Fernando Eustáquio Dantas dos Santos ao Edital IFMG nº 1225/2026 (Professor Visitante, Física).

O repositório tem três partes:

| Parte | O que faz | Como rodar |
| --- | --- | --- |
| `alocacao/` | Gera campi sintéticos, calcula a alocação ótima exata por fluxo máximo e diagnostica o gargalo pelo corte mínimo | `import alocacao` |
| `reproduzir.py` e `notebooks/` | Reproduz os resultados preliminares (Seção 3.3 do projeto) | `python reproduzir.py` |
| `prototipo/` | Lê uma planilha de equipe e projetos e mostra a alocação, a ocupação α e a demanda descoberta | `streamlit run prototipo/app.py` |

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q                        # 8 testes, menos de 1 s
```

## O modelo mínimo

- Horas livres de cada docente: 40 h menos regência (14 a 18 h), gestão (0 a 6 h) e preparo (6 h), conforme a Resolução CONSUP/IFMG nº 36/2021.
- Um projeto para cada três docentes; cada docente é apto, em média, a 3 projetos e dedica no máximo 8 h semanais a cada um.
- Metade dos projetos é remunerada (Lei 12.772/2012, art. 21, XII); todos os docentes estão em DE, como no IFMG real (Portal da Transparência, set/2026: 1.066 de 1.068 docentes EBTT efetivos, 99,8%), e, com o teto ligado, somam no máximo 8 h semanais nesses projetos (art. 21, § 4º: 416 h/ano).
- Ocupação α = horas demandadas ÷ horas livres.

Rede de fluxo: `fonte → docente (C_i) → [nó DE, 8 h] → projeto (8 h por par apto) → sumidouro (D_j)`. O fluxo máximo é a maior quantidade de horas que qualquer alocação consegue atender (teorema do fluxo máximo e corte mínimo). Com coordenação obrigatória, limite de projetos por pessoa e equidade, o problema deixa de ser um fluxo e passa a ser NP-difícil; aí entram o MILP e o Monte Carlo do projeto.

## Resultados (sementes fixas: os números são sempre os mesmos)

- A chance de cobrir 100% da demanda cai a 50% perto de α ≈ 0,68 com 48 docentes e perto de α ≈ 0,33 com 384.
- A demanda não atendida u(α) quase não depende do tamanho do campus: com α = 0,8, fica entre 4,0% e 6,0%.
- Com 192 docentes e α = 0,85, o teto de DE eleva u de 6,5% para 14,2% (diferença pareada de 7,7 ± 0,4 pontos). `sensibilidade_de.py` mostra o efeito com 60%, 75%, 90% e 100% em DE.

Tabelas em `resultados/*.csv`, figuras em `resultados/*.png`.

## Protótipo

O arquivo `dados_exemplo/equipe_ficticia.xlsx` traz uma equipe e uma carteira **fictícias**. Com o teto ligado, a carteira usa 74% das horas livres e mesmo assim deixa 8,3% da demanda descoberta (todos em DE). Sem o teto, cobre tudo. Para usar dados próprios, mantenha as abas e colunas do exemplo.

### Por que falta e o que resolve

O fluxo máximo diz quanto falta; o corte mínimo diz por quê. Para cada projeto descoberto, o protótipo lista as regras que o seguram (pessoas sem horas livres, no teto de 8 h da DE ou no limite de 8 h por projeto) e quantas horas livres sobram em quem não tem competência para ele. Depois testa, uma a uma, as ações possíveis (capacitar ou incluir uma pessoa num projeto descoberto, liberar 4 h de quem está esgotado), recalcula o ótimo exato e mostra as que mais recuperam demanda. No exemplo fictício, capacitar Diego em P06 zera a demanda descoberta. Na versão web, o botão "Testar" aplica a ação na tela.

O total atendido e as recomendações não dependem da alocação escolhida. Quando há várias alocações ótimas, a lista de quem trava pode variar entre a versão Python e a web, porque cada uma escolhe uma das alocações ótimas.

Há duas versões do protótipo, com o mesmo modelo e os mesmos números:

- `prototipo/web/index.html`: versão web, um arquivo só, sem instalar nada. Abra no navegador (funciona sem internet). Calcula o fluxo máximo em JavaScript (algoritmo de Dinic), lê a planilha `.xlsx` no próprio navegador e permite ligar e desligar o teto, mudar a demanda e afastar pessoas clicando no nome. Foi conferida contra a versão Python em 40 instâncias aleatórias (diferença máxima de 1e-12 h no total atendido; recomendações idênticas nas 40).
- `prototipo/app.py`: versão Streamlit (`streamlit run prototipo/app.py`).

## Licença

MIT.
