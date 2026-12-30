# Combustível x Dólar x IPCA

[![Pipeline](https://github.com/andredx12/combustivel-dolar-ipca/actions/workflows/pipeline.yml/badge.svg)](https://github.com/andredx12/combustivel-dolar-ipca/actions/workflows/pipeline.yml)

Neste projeto eu cruzei 1,66 milhão de coletas de preço da ANP com o dólar e o IPCA do Banco Central. Eu queria responder duas perguntas:

1. O combustível ficou mais caro mesmo, ou só acompanhou a inflação?
2. Quando o dólar sobe, o preço na bomba sobe junto?

![Gasolina na bomba e corrigida pelo IPCA](figuras/gasolina_real.png)

## O que eu encontrei

Comparei janeiro de 2024 com novembro de 2026:

| Produto | Jan/2024 | Nov/2026 | Alta na bomba | Alta acima da inflação |
|---|---:|---:|---:|---:|
| Diesel S10 | R$ 5,99 | R$ 7,28 | 21,6% | 6,9% |
| Etanol | R$ 3,70 | R$ 4,46 | 20,5% | 6,0% |
| Gasolina | R$ 5,61 | R$ 6,50 | 15,9% | 1,9% |

- **Vi que a gasolina quase empatou com a inflação.** Subiu 15,9% na bomba, mas só 1,9% em termos reais.
- **Notei que o diesel saltou com o dólar parado.** Em março de 2026 o S10 foi de R$ 6,15 para R$ 7,08, enquanto o dólar foi de R$ 5,20 para R$ 5,23.
- **Mês a mês, não achei relação forte com o dólar.** Testei o mesmo mês e até 3 meses de defasagem, e a maior correlação foi 0,38.

![Diesel S10 e dólar em índice](figuras/diesel_dolar.png)

### O que eu não posso concluir

Eu tenho pouco mais de 30 meses e testei 12 combinações, então uma correlação de 0,38 pode ser acaso. Também não incluí petróleo, política de preços das refinarias nem impostos, que pesam no preço da bomba. Por isso eu não afirmo que o dólar não influencia, só que ele não explica sozinho.

## Como eu montei

```mermaid
flowchart LR
    A[Dataset no Kaggle<br/>ANP 2024 e 2025] --> D[Preço médio<br/>por mês]
    B[anp-incremental<br/>ANP 2026] --> D
    C[API do Banco Central<br/>dólar e IPCA] --> E[Junção e correção<br/>pela inflação]
    D --> E
    E --> F[DuckDB e Parquet]
```

Reaproveitei meus dois projetos anteriores com dados da ANP, o [brazil-fuel-data-pipeline](https://github.com/andredx12/brazil-fuel-data-pipeline) e o [anp-incremental](https://github.com/andredx12/anp-incremental). Como o segundo se atualiza toda semana, este também se atualiza: agendei o GitHub Actions para rodar toda segunda e publicar o resultado na [Release "Dados atualizados"](https://github.com/andredx12/combustivel-dolar-ipca/releases/tag/dados).

| Arquivo | O que faço nele |
|---|---|
| `src/bcb.py` | Busco as séries do Banco Central e tento de novo se a API falhar |
| `src/anp.py` | Calculo o preço médio mensal a partir das duas fontes da ANP |
| `src/transformar.py` | Junto tudo, corrijo pela inflação e calculo as correlações |
| `src/pipeline.py` | Rodo as etapas e monto o modelo no DuckDB |

## Decisões que tomei

**Corrigi pelo IPCA acumulado.** Transformei a variação mensal em índice e trouxe todos os preços para reais do último mês. Sem isso, eu estaria comparando valores com poder de compra diferente.

**Comparei variações, não preços.** Preço e dólar tendem a subir ao longo dos anos, e isso cria correlação mesmo sem relação entre os dois. Por isso usei a variação de um mês para o outro.

**Paro se algo estiver errado.** Fiz o pipeline dar erro se faltar um mês no meio da série, se as duas fontes da ANP tiverem o mesmo mês ou se o Banco Central mandar valor vazio.

**Descarto o mês sem inflação.** O IPCA pode sair depois do preço da ANP. Quando isso acontece, espero o próximo ciclo em vez de estimar.

## Como eu testei

Escrevi 9 testes com `pytest`. No que eu mais gosto, confiro que um preço que sobe igual à inflação tem alta real de zero. Em outro, monto um repasse do dólar com um mês de atraso e confiro se o meu cálculo encontra ele.

## Como rodar o meu projeto

```bash
git clone https://github.com/andredx12/combustivel-dolar-ipca.git
cd combustivel-dolar-ipca
pip install -r requirements.txt
pytest
python src/pipeline.py
```

Deixei a análise com os gráficos em [`notebooks/analise.ipynb`](notebooks/analise.ipynb) e também no [Kaggle](https://www.kaggle.com/code/andeklekkdk/combustivel-x-dolar-x-ipca).

## Tecnologias que usei

Python, pandas, DuckDB, SQL, Parquet, pytest, Matplotlib e GitHub Actions.

## De onde tirei os dados

- [Série Histórica de Preços de Combustíveis, ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis). Uso a média simples das coletas, sem peso por volume vendido.
- [Banco Central, SGS](https://dadosabertos.bcb.gov.br): séries 3698 (dólar de venda, média do mês) e 433 (IPCA).

## Sobre mim

Sou o **André Quintino**, estudante de Engenharia de Software na UMC.

[LinkedIn](https://www.linkedin.com/in/andre-quintino-dev) · [GitHub](https://github.com/andredx12) · [Kaggle](https://www.kaggle.com/andeklekkdk)
