import os.path
import sqlite3
from flask import Flask, jsonify
from flask_cors import CORS
from etl_clima import executar_etl

app = Flask(__name__)
CORS(app)

CAMINHO_BANCO = os.path.join(os.path.dirname(__file__), "..", "data", "midia_parana.db")

def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao

@app.route("/api/clima", methods=["GET"])
def listar_clima():
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute("""
        SELECT id, cidade, temperatura, velocidade_vento, condicao, data_coleta
        FROM registros_clima
        ORDER BY id DESC
        LIMIT 15
    """)
    registros = [dict(linha) for linha in cursor.fetchall()]
    conexao.close()
    return jsonify(registros)

@app.route("/api/resumo", methods=["GET"] )
def resumo_por_cidade():
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute("""
        SELECT 
            cidade,
            ROUND(AVG(temperatura), 1) AS media_temp,
            MAX(temperatura) AS max_temp,
            MIN(temperatura) AS min_temp,
            COUNT(*) AS total_coletas
        FROM registros_clima
        GROUP BY cidade
    """)
    resumo = [dict(linha) for linha in cursor.fetchall()]
    conexao.close()
    return jsonify(resumo)

@app.route("/api/atualizar", methods=["POST"])
def rodar_etl():
    executar_etl()
    return jsonify({"mensagem: " : "ETL executado e dados atualizados com sucesso!"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
