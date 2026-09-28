# pokedex-api

#7DaysOfCode

API dedicada a personagens de jogos da franquia Pokémon, construída com FastAPI. Consulta a [PokéAPI](https://pokeapi.co/) e devolve os dados de um Pokémon em português.

Projeto desenvolvido durante o desafio [#7DaysOfCode](https://7daysofcode.io/) da Alura.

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

## Testes

```powershell
pytest
```
