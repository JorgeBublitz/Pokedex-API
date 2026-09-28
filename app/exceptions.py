class PersonagemNaoEncontrado(Exception):
    """Indica que a PokéAPI não encontrou o personagem solicitado."""


class NomePersonagemInvalido(ValueError):
    """Indica que o nome informado não pode ser pesquisado."""


class ServicoPersonagensIndisponivel(ConnectionError):
    """Indica indisponibilidade temporária da PokéAPI."""


class RespostaPokeAPIInvalida(Exception):
    """Indica que a PokéAPI devolveu dados inesperados."""
