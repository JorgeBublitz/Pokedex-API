from dataclasses import dataclass
from typing import Any, Mapping

@dataclass
class Personagem:
    nome: str
    altura: int
    peso: int
    tipos: list[str]

    def resumo(self) -> str:
        """Retorna uma descrição amigável do personagem."""
        tipos_em_portugues = {"electric": "elétrico"}
        tipos = [tipos_em_portugues.get(tipo, tipo) for tipo in self.tipos]
        descricao_tipos = " e ".join(tipos)
        unidade_tipo = "tipo" if len(tipos) == 1 else "tipos"
        return (
            f"{self.nome.title()} é do {unidade_tipo} {descricao_tipos}, "
            f"pesa {self.peso / 10:g}kg e mede {self.altura * 10:g}cm."
        )


def montar_personagem(dados_json: Mapping[str, Any]) -> Personagem:
    """Transforma a resposta crua da PokéAPI em um objeto Personagem."""
    tipos = [tipo["type"]["name"] for tipo in dados_json["types"]]
    return Personagem(
        nome=dados_json["name"],
        altura=dados_json["height"],
        peso=dados_json["weight"],
        tipos=tipos,
    )
