<p align="center"><img src="./assets/banner.svg" alt="Pokedex-API — Async FastAPI Service" width="100%" /></p>

<div align="center">

<h1>Pokédex API</h1>

<p>
  <strong>API REST resiliente em FastAPI para consulta à PokéAPI com cache LRU, retentativas e mapeamento explícito de falhas</strong>
</p>

<p>
  <a href="https://github.com/JorgeBublitz/pokedex-api/actions/workflows/ci.yml"><img src="https://github.com/JorgeBublitz/pokedex-api/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.13" />
  <img src="https://img.shields.io/badge/FastAPI-0.141-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Pytest-6_Testes-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="Pytest" />
  <img src="https://img.shields.io/badge/Docker-Python_Slim-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker" />
</p>

<p>
  <a href="#visão-geral">Visão Geral</a> ·
  <a href="#funcionalidades">Funcionalidades</a> ·
  <a href="#arquitetura--estrutura">Arquitetura</a> ·
  <a href="#como-rodar">Como Rodar</a>
</p>

</div>

---

## Visão Geral

A **Pokédex API** (`v1.1.0`) é um serviço HTTP em **Python 3.13 + FastAPI** que atua como gateway resiliente sobre a [PokéAPI](https://pokeapi.co/). A aplicação normaliza e valida consultas de personagens, aplica cache em memória para reduzir latência e chamadas externas, limita o tamanho de payloads recebidos e traduz falhas do serviço upstream em códigos HTTP semânticos (`404`, `422`, `502`, `503`).

---

## Funcionalidades

- **Consulta normalizada de Pokémon:** aceita o nome do personagem, normaliza espaços/caixa (`strip().lower()`) e retorna `nome`, `altura`, `peso` e `tipos` validados via Pydantic (`PersonagemResponse`).
- **Cache em memória (`lru_cache`):** mantém até **128** consultas bem-sucedidas em cache para respostas instantâneas em requisições repetidas.
- **Resiliência na integração externa:** cliente HTTP (`urllib.request`) com timeout de **10s**, até **2 tentativas** automáticas para erros transitórios e limite rígido de **1 MB** por resposta upstream.
- **Mapeamento semântico de exceções de domínio:** separa `NomePersonagemInvalido` (`422`), `PersonagemNaoEncontrado` (`404`), `RespostaPokeAPIInvalida` (`502`) e `ServicoPersonagensIndisponivel` (`503`).
- **Health check & OpenAPI:** endpoint `/health` e documentação interativa gerada automaticamente pelo FastAPI em `/docs` e `/redoc`.

---

## Arquitetura & Estrutura

```mermaid
flowchart LR
    Client["Cliente HTTP / Swagger"] --> Middleware["Middleware de Headers\nde Segurança"]
    Middleware --> API["FastAPI\n(app/main.py)"]
    API --> Service["Cliente PokéAPI\n(app/pokeapi.py + LRU Cache)"]
    Service --> Models["Modelo Personagem\n(app/models.py)"]
    Service --> Upstream["PokéAPI v2\n(Timeout 10s · Retry 2x)"]
```

```text
pokedex-api/
├── .github/workflows/
│   └── ci.yml                  # Pipeline CI (Python 3.13 + pytest -v)
├── app/
│   ├── __init__.py
│   ├── main.py                 # App FastAPI, middleware de segurança e rotas HTTP
│   ├── pokeapi.py              # Cliente PokéAPI com validação, LRU cache, retry e limite de 1 MB
│   ├── models.py               # Dataclass Personagem e parser montar_personagem
│   └── exceptions.py           # Exceções de domínio tipadas
├── tests/
│   └── test_personagens.py     # 6 testes automatizados com TestClient e monkeypatch
├── Dockerfile                  # Imagem python:3.13-slim (Uvicorn na porta 8000)
├── pytest.ini
└── requirements.txt
```

---

## Endpoints / Módulos Principais

| Método | Rota | Descrição | Retornos |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Verifica a disponibilidade do serviço (`{"status": "ok"}`) | `200 OK` |
| `GET` | `/personagens/{nome}` | Consulta e retorna `{ nome, altura, peso, tipos }` do Pokémon | `200 OK` · `404` · `422` · `502` · `503` |
| `GET` | `/docs` | Documentação interativa Swagger UI (nativa do FastAPI) | `200 OK` |

---

## Qualidade & Segurança

- **Validação estrita de entrada:** rejeita nomes vazios, acima de 100 caracteres, bytes NUL (`\x00`) e caracteres de controle (`ord(ch) < 32`) com `422 Unprocessable Entity`, além de aplicar URL-encoding seguro (`urllib.parse.quote`) antes de montar a URL da PokéAPI.
- **Proteção contra payloads excessivos:** verifica `Content-Length` e limita a leitura do corpo da resposta upstream a `1_000_000` bytes (`TAMANHO_MAXIMO_RESPOSTA`), prevenindo consumo excessivo de memória.
- **Cabeçalhos de segurança HTTP:** middleware injeta `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` e `Referrer-Policy: no-referrer` em todas as respostas.
- **Testes isolados e determinísticos:** 6 testes em `tests/test_personagens.py` utilizando `FastAPI TestClient` + `monkeypatch` (zero dependência de rede em CI), cobrindo `/health`, headers de segurança, retorno `200`, `404`, `422`, `502` e `503`.
- **CI & Containerização:** GitHub Actions executa `pytest -v` em Python 3.13; `Dockerfile` utiliza `python:3.13-slim` com `PYTHONDONTWRITEBYTECODE=1` e `PYTHONUNBUFFERED=1`.

---

## Como Rodar

### Execução Local (Python 3.13+)

```bash
git clone https://github.com/JorgeBublitz/pokedex-api.git
cd pokedex-api

python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# Linux/macOS:          source .venv/bin/activate

pip install -r requirements.txt

# Subir servidor de desenvolvimento (porta 8000)
uvicorn app.main:app --reload

# Executar testes automatizados
pytest -v
```

### Execução com Docker

```bash
docker build -t pokedex-api .
docker run -p 8000:8000 pokedex-api
```

Acesse `http://localhost:8000/docs` para testar via Swagger UI ou `http://localhost:8000/personagens/pikachu`.

---

Desenvolvido por Jorge Bublitz

