from fastapi.testclient import TestClient

import app.main as main
from app.exceptions import (
    NomePersonagemInvalido,
    PersonagemNaoEncontrado,
    RespostaPokeAPIInvalida,
    ServicoPersonagensIndisponivel,
)
from app.models import Personagem

cliente = TestClient(main.app)


def test_health_retorna_ok_e_headers_seguranca():
    resposta = cliente.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}
    assert resposta.headers["X-Content-Type-Options"] == "nosniff"
    assert resposta.headers["X-Frame-Options"] == "DENY"
    assert resposta.headers["Referrer-Policy"] == "no-referrer"


def test_busca_pikachu_retorna_200_e_nome(monkeypatch):
    monkeypatch.setattr(
        main,
        "buscar_personagem",
        lambda nome: Personagem(nome="pikachu", altura=4, peso=60, tipos=["electric"]),
    )

    resposta = cliente.get("/personagens/pikachu")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "nome": "pikachu",
        "altura": 4,
        "peso": 60,
        "tipos": ["electric"],
    }


def test_personagem_inexistente_retorna_404(monkeypatch):
    def buscar_personagem_inexistente(nome: str):
        raise PersonagemNaoEncontrado(nome)

    monkeypatch.setattr(main, "buscar_personagem", buscar_personagem_inexistente)

    resposta = cliente.get("/personagens/personagem-inexistente")

    assert resposta.status_code == 404


def test_nome_invalido_retorna_422(monkeypatch):
    def buscar_invalido(nome: str):
        raise NomePersonagemInvalido("Nome inválido.")

    monkeypatch.setattr(main, "buscar_personagem", buscar_invalido)

    resposta = cliente.get("/personagens/%20")

    assert resposta.status_code == 422


def test_upstream_invalido_retorna_502(monkeypatch):
    def buscar_payload_quebrado(nome: str):
        raise RespostaPokeAPIInvalida("Payload inválido.")

    monkeypatch.setattr(main, "buscar_personagem", buscar_payload_quebrado)

    resposta = cliente.get("/personagens/pikachu")

    assert resposta.status_code == 502


def test_upstream_indisponivel_retorna_503(monkeypatch):
    def buscar_fora_do_ar(nome: str):
        raise ServicoPersonagensIndisponivel("Timeout.")

    monkeypatch.setattr(main, "buscar_personagem", buscar_fora_do_ar)

    resposta = cliente.get("/personagens/pikachu")

    assert resposta.status_code == 503
