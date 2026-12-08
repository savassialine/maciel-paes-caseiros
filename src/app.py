
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from pathlib import Path

app = Flask(__name__)

BANCO = Path(__file__).resolve().parent.parent / "maciel.db"

from contextlib import contextmanager


@contextmanager
def conectar_banco():
    conexao = sqlite3.connect(BANCO)
    conexao.row_factory = sqlite3.Row

    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def criar_tabela():
    with conectar_banco() as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                telefone TEXT NOT NULL
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                preco REAL NOT NULL
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                produto_id INTEGER NOT NULL,
                quantidade INTEGER NOT NULL,
                valor_total REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pendente',
                FOREIGN KEY (cliente_id) REFERENCES clientes(id),
                FOREIGN KEY (produto_id) REFERENCES produtos(id)
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS despesas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                valor REAL NOT NULL,
                data TEXT NOT NULL
            )
        """)


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/clientes", methods=["GET", "POST"])
def clientes():
    criar_tabela()

    if request.method == "POST":
        nome = request.form["nome"].strip()
        telefone = request.form["telefone"].strip()

        if nome and telefone:
            with conectar_banco() as conexao:
                conexao.execute(
                    "INSERT INTO clientes (nome, telefone) VALUES (?, ?)",
                    (nome, telefone)
                )

        return redirect(url_for("clientes"))

    with conectar_banco() as conexao:
        lista_clientes = conexao.execute(
            "SELECT * FROM clientes ORDER BY nome"
        ).fetchall()

    return render_template(
        "clientes.html",
        clientes=lista_clientes
    )


@app.route("/produtos", methods=["GET", "POST"])
def produtos():
    criar_tabela()

    if request.method == "POST":
        nome = request.form["nome"].strip()
        preco = float(request.form["preco"])

        if nome and preco > 0:
            with conectar_banco() as conexao:
                conexao.execute(
                    "INSERT INTO produtos (nome, preco) VALUES (?, ?)",
                    (nome, preco)
                )

        return redirect(url_for("produtos"))

    with conectar_banco() as conexao:
        lista_produtos = conexao.execute(
            "SELECT * FROM produtos ORDER BY nome"
        ).fetchall()

    return render_template(
        "produtos.html",
        produtos=lista_produtos
    )


@app.route("/pedidos", methods=["GET", "POST"])
def pedidos():
    criar_tabela()

    if request.method == "POST":
        cliente_id = request.form["cliente_id"]
        produto_id = request.form["produto_id"]
        quantidade = int(request.form["quantidade"])

        with conectar_banco() as conexao:
            produto = conexao.execute(
                "SELECT preco FROM produtos WHERE id = ?",
                (produto_id,)
            ).fetchone()

            if produto and quantidade > 0:
                valor_total = produto["preco"] * quantidade

                conexao.execute(
                    """
                    INSERT INTO pedidos
                    (cliente_id, produto_id, quantidade, valor_total)
                    VALUES (?, ?, ?, ?)
                    """,
                    (cliente_id, produto_id, quantidade, valor_total)
                )

        return redirect(url_for("pedidos"))

    with conectar_banco() as conexao:
        lista_clientes = conexao.execute(
            "SELECT * FROM clientes ORDER BY nome"
        ).fetchall()

        lista_produtos = conexao.execute(
            "SELECT * FROM produtos ORDER BY nome"
        ).fetchall()

        lista_pedidos = conexao.execute(
            """
            SELECT pedidos.*, clientes.nome AS cliente,
                   produtos.nome AS produto
            FROM pedidos
            JOIN clientes ON pedidos.cliente_id = clientes.id
            JOIN produtos ON pedidos.produto_id = produtos.id
            ORDER BY pedidos.id DESC
            """
        ).fetchall()

    return render_template(
        "pedidos.html",
        clientes=lista_clientes,
        produtos=lista_produtos,
        pedidos=lista_pedidos
    )


@app.route("/pagamentos", methods=["GET", "POST"])
def pagamentos():
    criar_tabela()

    if request.method == "POST":
        pedido_id = request.form["pedido_id"]

        with conectar_banco() as conexao:
            conexao.execute(
                "UPDATE pedidos SET status = 'Pago' WHERE id = ?",
                (pedido_id,)
            )

        return redirect(url_for("pagamentos"))

    with conectar_banco() as conexao:
        lista_pedidos = conexao.execute(
            """
            SELECT pedidos.*, clientes.nome AS cliente,
                   produtos.nome AS produto
            FROM pedidos
            JOIN clientes ON pedidos.cliente_id = clientes.id
            JOIN produtos ON pedidos.produto_id = produtos.id
            ORDER BY pedidos.id DESC
            """
        ).fetchall()

    return render_template(
        "pagamentos.html",
        pedidos=lista_pedidos
    )



@app.route("/despesas", methods=["GET", "POST"])
def despesas():
    criar_tabela()

    if request.method == "POST":
        descricao = request.form["descricao"].strip()
        valor = float(request.form["valor"])
        data = request.form["data"]

        if descricao and valor > 0 and data:
            with conectar_banco() as conexao:
                conexao.execute(
                    """
                    INSERT INTO despesas (descricao, valor, data)
                    VALUES (?, ?, ?)
                    """,
                    (descricao, valor, data)
                )

        return redirect(url_for("despesas"))

    with conectar_banco() as conexao:
        lista_despesas = conexao.execute(
            "SELECT * FROM despesas ORDER BY data DESC"
        ).fetchall()

    return render_template(
        "despesas.html",
        despesas=lista_despesas
    )


if __name__ == "__main__":
    criar_tabela()
    app.run(debug=True)