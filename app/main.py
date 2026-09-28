from dataclasses import asdict

from fastapi import FastAPI, HTTPException

from .exceptions import (
    NomePersonagemInvalido,
    PersonagemNaoEncontrado,
    RespostaPokeAPIInvalida,
    ServicoPersonagensIndisponivel,
)
from .pokeapi import buscar_personagem

app = FastAPI(title="Pokédex API")


@app.get("/personagens/{nome}")
def obter_personagem(nome: str) -> dict:
    """Retorna os dados de um personagem consultado na PokéAPI."""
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
        raise HTTPException(status_code=503, detail="Serviço de personagens temporariamente indisponível.") from erro
    except RespostaPokeAPIInvalida as erro:
        raise HTTPException(status_code=502, detail="O serviço de personagens retornou dados inválidos.") from erro

    return asdict(personagem)
