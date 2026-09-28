from fastapi.testclient import TestClient

import app.main as main
from app.exceptions import PersonagemNaoEncontrado
from app.models import Personagem

cliente = TestClient(main.app)


def test_busca_pikachu_retorna_200_e_nome(monkeypatch):
    monkeypatch.setattr(
        main,
        "buscar_personagem",
        lambda nome: Personagem(nome="pikachu", altura=4, peso=60, tipos=["electric"]),
    )

    resposta = cliente.get("/personagens/pikachu")

    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "pikachu"


def test_personagem_inexistente_retorna_404(monkeypatch):
    def buscar_personagem_inexistente(nome: str):
        raise PersonagemNaoEncontrado(nome)

    monkeypatch.setattr(main, "buscar_personagem", buscar_personagem_inexistente)

    resposta = cliente.get("/personagens/personagem-inexistente")

    assert resposta.status_code == 404
