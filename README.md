# pokedex-api

#7DaysOfCode

API dedicada a personagens de jogos da franquia Pokémon, construída com FastAPI. Consulta a [PokéAPI](https://pokeapi.co/) e devolve os dados de um Pokémon em português.

Projeto desenvolvido durante o desafio [#7DaysOfCode](https://7daysofcode.io/) da Alura.

## Sobre o desafio

Esta trilha do 7DaysOfCode é a **"Vibe Coding com Claude Code"**: ao longo de 7 dias, cada desafio soma uma parte no mesmo projeto, guiando uma IA (o Claude Code) para programar em conjunto, em vez de escrever cada linha manualmente. A proposta não é "deixar a IA fazer tudo sem entender nada" — quem participa comanda as decisões (o que construir, quais tratamentos de erro fazem sentido, como testar), lê o que foi gerado e pede ajustes; a IA entra como parceira de codificação, não como substituta do raciocínio.

O objetivo final (Dia 7) é ter uma **Pokédex API** funcional publicada na internet, consumindo a PokéAPI para devolver dados de personagens Pokémon. Este repositório documenta esse percurso: a API que consulta a PokéAPI, trata os erros possíveis (nome inválido, Pokémon inexistente, serviço fora do ar) e é validada por testes automatizados.

## Estrutura

```text
pokedex-api/
├── app/
│   ├── main.py       # Rotas da API (FastAPI)
│   ├── pokeapi.py    # Integração com a PokéAPI
│   ├── models.py     # Modelo Personagem
│   └── exceptions.py # Exceções de domínio
├── tests/
│   └── test_personagens.py
├── requirements.txt
└── README.md
```

## Como executar

Crie e ative um ambiente virtual, instale as dependências e suba a aplicação:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`.

## Endpoints

### `GET /personagens/{nome}`

Retorna os dados de um Pokémon consultado na PokéAPI.

```bash
curl http://127.0.0.1:8000/personagens/pikachu
```

```json
{
  "nome": "pikachu",
  "altura": 4,
  "peso": 60,
  "tipos": ["electric"]
}
```

| Situação | Status | Resposta |
|---|---|---|
| Pokémon encontrado | `200` | Dados do personagem |
| Nome vazio ou maior que 100 caracteres | `422` | Mensagem de nome inválido |
| Pokémon não existe na PokéAPI | `404` | "Personagem não foi encontrado" |
| PokéAPI fora do ar após as tentativas | `503` | Serviço indisponível |
| PokéAPI responde com dados corrompidos | `502` | Resposta inválida |

## Como o código é organizado

O projeto segue uma separação por responsabilidade, para manter a lógica de domínio livre de detalhes de rede e fácil de testar:

- **`main.py`** — camada HTTP. Define a rota, chama `buscar_personagem` e traduz cada exceção de domínio em um status HTTP. Não sabe nada sobre como o Pokémon é buscado.
- **`pokeapi.py`** — camada de integração. Monta a URL, faz a chamada à PokéAPI e decide o que fazer com cada tipo de falha de rede. Detalhes de implementação:
  - **Cache em memória** (`functools.lru_cache`) evita repetir requisições para nomes já consultados.
  - **Retry automático** (até `TENTATIVAS_MAXIMAS = 2`) para lidar com instabilidades de rede, sem tentar de novo em caso de 404 (que é uma resposta válida de "não existe").
  - **Limite de tamanho de resposta** (`TAMANHO_MAXIMO_RESPOSTA`) protege contra respostas anormalmente grandes.
  - **Timeout** de 10s evita que a API fique pendurada esperando a PokéAPI.
- **`models.py`** — regra de domínio pura, sem I/O. `montar_personagem` converte o JSON cru da PokéAPI em um objeto `Personagem`; o método `resumo()` gera uma frase amigável (ex: "Pikachu é do tipo elétrico, pesa 6kg e mede 40cm").
- **`exceptions.py`** — vocabulário de erros do domínio (`PersonagemNaoEncontrado`, `NomePersonagemInvalido`, `ServicoPersonagensIndisponivel`, `RespostaPokeAPIInvalida`), usado para que `main.py` decida o status HTTP sem precisar conhecer detalhes de rede.

Essa divisão permite testar a rota (`tests/test_personagens.py`) substituindo `buscar_personagem` por um dublê (`monkeypatch`), sem depender da PokéAPI estar no ar durante os testes.

## Testes

```powershell
pytest
```

## Execução com Docker & CI

[![CI](https://github.com/JorgeBublitz/pokedex-api/actions/workflows/ci.yml/badge.svg)](https://github.com/JorgeBublitz/pokedex-api/actions/workflows/ci.yml)

```bash
docker build -t pokedex-api .
docker run -p 8000:8000 pokedex-api
```
