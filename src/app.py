
from flask import Flask, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Maciel - Pães Caseiros</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #fffaf3;
            color: #4b3025;
            text-align: center;
            padding: 40px 20px;
        }
        .container {
            max-width: 650px;
            margin: auto;
            background: white;
            padding: 35px;
            border-radius: 15px;
            box-shadow: 0 3px 12px #00000015;
        }
        h1 {
            color: #8b572a;
        }
        .menu {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
            gap: 12px;
            margin-top: 30px;
        }
        .item {
            background: #f4e4d3;
            padding: 20px;
            border-radius: 10px;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Maciel - Pães Caseiros</h1>
        <p>Bem-vindo ao sistema de gestão!</p>

        <div class="menu">
            <div class="item">Clientes</div>
            <div class="item">Produtos</div>
            <div class="item">Pedidos</div>
            <div class="item">Despesas</div>
            <div class="item">Pagamentos</div>
        </div>
    </div>
</body>
</html>
"""

@app.route("/")
def inicio():
    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(debug=True)
