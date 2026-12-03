from dataclasses import asdict

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel

from .exceptions import (
    NomePersonagemInvalido,
    PersonagemNaoEncontrado,
    RespostaPokeAPIInvalida,
    ServicoPersonagensIndisponivel,
)
from .pokeapi import buscar_personagem

app = FastAPI(title="Pokédex API", version="1.1.0")


class PersonagemResponse(BaseModel):
    nome: str
    altura: int
    peso: int
    tipos: list[str]


@app.middleware("http")
async def adicionar_headers_seguranca(request: Request, call_next) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Verifica a disponibilidade do serviço."""
    return {"status": "ok"}


@app.get("/personagens/{nome}", response_model=PersonagemResponse)
def obter_personagem(nome: str) -> dict:
    """Retorna os dados de um personagem consultado na PokéAPI."""
    if "\x00" in nome or any(ord(ch) < 32 for ch in nome):
        raise HTTPException(status_code=422, detail="Nome do personagem contém caracteres inválidos.")

    try:
        personagem = buscar_personagem(nome)
    except NomePersonagemInvalido as erro:
        raise HTTPException(status_code=422, detail=str(erro)) from erro
    except PersonagemNaoEncontrado as erro:
        raise HTTPException(
            status_code=404,
            detail=f"Personagem '{erro}' não foi encontrado.",
        ) from erro
    except ServicoPersonagensIndisponivel as erro:
        raise HTTPException(
            status_code=503,
            detail="Serviço de personagens temporariamente indisponível.",
        ) from erro
    except RespostaPokeAPIInvalida as erro:
        raise HTTPException(
            status_code=502,
            detail="O serviço de personagens retornou dados inválidos.",
        ) from erro

    return asdict(personagem)
