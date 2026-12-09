# Monitor Regional Paraná

Pipeline de dados ETL, API REST e visualização analítica para monitoramento meteorológico das principais praças do Paraná (Curitiba, Londrina e Maringá).

## Visualizações

![Visão Geral do Projeto - Power BI e Dashboard Web](docs/preview-projeto.png)

## Arquitetura e Fluxo de Dados

1. **Extração e Transformação (`backend/etl_clima.py`):** Consumo da API pública Open-Meteo via `requests`, padronização dos códigos meteorológicos (WMO) e tratamento de tipagem.
2. **Carga (`data/`):** Persistência relacional em banco **SQLite** (`midia_parana.db`) e exportação automática para arquivo plano **CSV** (`dados_clima.csv`) para consumo em ferramentas de BI.
3. **API REST (`backend/api.py`):** Servidor **Flask** expondo endpoints JSON com consultas SQL agregadas (`AVG`, `MIN`, `MAX`, `GROUP BY`) e gatilho remoto para execução do pipeline.
4. **Visualização (`frontend/` e Power BI):** Dashboard web responsivo desenvolvido com HTML5, CSS3, JavaScript (ES6+) e Chart.js, acompanhado de relatório analítico no Power BI Desktop.

## Tecnologias Utilizadas

- **Linguagem:** Python 3
- **Back-end e ETL:** Flask, Flask-CORS, Requests, SQLite3, Pathlib, CSV
- **Front-end:** HTML5, CSS3, JavaScript (Fetch API), Chart.js
- **Business Intelligence:** Power BI Desktop
- **Versionamento e Ambiente:** Git, GitHub.
 
## Estrutura do Projeto

```text
monitor-dados-pr/
├── backend/
│   ├── api.py            # Servidor REST e consultas SQL
│   └── etl_clima.py      # Pipeline ETL e exportação CSV
├── data/
│   ├── midia_parana.db   # Banco de dados SQLite
│   └── dados_clima.csv   # Base exportada para BI
├── docs/
│   ├── dashboard-web.png
│   └── powerbi-relatorio.png
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
└── pyproject.toml