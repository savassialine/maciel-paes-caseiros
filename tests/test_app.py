
import pytest
from src.app import app


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    with app.test_client() as cliente:
        yield cliente


def test_pagina_inicial_carrega(cliente):
    resposta = cliente.get("/")
    assert resposta.status_code == 200


def test_nome_do_sistema_aparece(cliente):
    resposta = cliente.get("/")
    assert b"Maciel" in resposta.data
    assert b"Paes Caseiros" in resposta.data or "Pães Caseiros".encode("utf-8") in resposta.data


def test_menu_principal_aparece(cliente):
    resposta = cliente.get("/")
    assert b"Clientes" in resposta.data
    assert b"Produtos" in resposta.data
    assert b"Pedidos" in resposta.data
    assert b"Despesas" in resposta.data
    assert b"Pagamentos" in resposta.data
def test_todas_as_telas_carregam(cliente):
    paginas = [
        "/clientes",
        "/produtos",
        "/pedidos",
        "/pagamentos",
        "/despesas"
    ]

    for pagina in paginas:
        resposta = cliente.get(pagina)
        assert resposta.status_code == 200