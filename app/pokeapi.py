import json
import logging
from functools import lru_cache
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from .exceptions import (
    NomePersonagemInvalido,
    PersonagemNaoEncontrado,
    RespostaPokeAPIInvalida,
    ServicoPersonagensIndisponivel,
)
from .models import Personagem, montar_personagem

logger = logging.getLogger(__name__)
TENTATIVAS_MAXIMAS = 2
TEMPO_LIMITE_SEGUNDOS = 10
TAMANHO_MAXIMO_RESPOSTA = 1_000_000


def buscar_personagem(nome: str) -> Personagem:
    """Busca um Pokémon na PokéAPI pelo nome e retorna um objeto Personagem."""
    nome_normalizado = nome.strip().lower()
    if not nome_normalizado or len(nome_normalizado) > 100:
        raise NomePersonagemInvalido("Informe um nome de personagem entre 1 e 100 caracteres.")

    return _buscar_personagem_em_cache(nome_normalizado)


@lru_cache(maxsize=128)
def _buscar_personagem_em_cache(nome: str) -> Personagem:
    """Consulta a PokéAPI e mantém as últimas buscas bem-sucedidas em memória."""
    url = f"https://pokeapi.co/api/v2/pokemon/{quote(nome, safe='')}"
    requisicao = Request(url, headers={"User-Agent": "pokedex-api/1.0"})

    for tentativa in range(1, TENTATIVAS_MAXIMAS + 1):
        try:
            with urlopen(requisicao, timeout=TEMPO_LIMITE_SEGUNDOS) as resposta:
                tamanho = resposta.headers.get("Content-Length")
                if tamanho and tamanho.isdigit() and int(tamanho) > TAMANHO_MAXIMO_RESPOSTA:
                    raise RespostaPokeAPIInvalida("A resposta da PokéAPI excede o tamanho permitido.")

                corpo = resposta.read(TAMANHO_MAXIMO_RESPOSTA + 1)
                if len(corpo) > TAMANHO_MAXIMO_RESPOSTA:
                    raise RespostaPokeAPIInvalida("A resposta da PokéAPI excede o tamanho permitido.")

            dados = json.loads(corpo)
            return montar_personagem(dados)
        except HTTPError as erro:
            if erro.code == 404:
                raise PersonagemNaoEncontrado(nome) from erro

            logger.warning("PokéAPI respondeu HTTP %s na tentativa %s.", erro.code, tentativa)
        except (URLError, TimeoutError) as erro:
            logger.warning("Falha ao consultar a PokéAPI na tentativa %s: %s", tentativa, erro)
        except (json.JSONDecodeError, KeyError, TypeError) as erro:
            logger.warning("PokéAPI devolveu dados inválidos: %s", erro)
            raise RespostaPokeAPIInvalida("A PokéAPI devolveu dados inválidos.") from erro

    raise ServicoPersonagensIndisponivel("Não foi possível consultar a PokéAPI no momento.")
