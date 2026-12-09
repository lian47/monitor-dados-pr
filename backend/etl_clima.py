import csv
from pathlib import Path
import sqlite3
from datetime import datetime
import requests

CAMINHO_BANCO = Path(__file__).resolve().parent.parent / "data" / "midia_parana.db"
CAMINHO_CSV = Path(__file__).resolve().parent.parent / "data" / "dados_clima.csv"

CIDADES = [
    {"nome": "Curitiba", "lat": -25.4284, "lon": -49.2733},
    {"nome": "Londrina", "lat": -23.3045, "lon": -51.1696},
    {"nome": "Maringa", "lat": -23.4205, "lon": -51.9333},
]


def traduzir_clima(codigo_wmo):
    mapa_codigos = {
        0: "Céu limpo",
        1: "Predominantemente limpo",
        2: "Parcialmente nublado",
        3: "Nublado",
        45: "Nevoeiro",
        61: "Chuva leve",
        63: "Chuva moderada",
        65: "Chuva forte",
        80: "Pancadas de chuva",
        95: "Trovoada",
    }
    return mapa_codigos.get(codigo_wmo, "Condição variada")


def criar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros_clima (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cidade TEXT NOT NULL,
            temperatura REAL NOT NULL,
            velocidade_vento REAL NOT NULL,
            condicao TEXT NOT NULL,
            data_coleta TEXT NOT NULL
        )
    """)

    conexao.commit()
    conexao.close()

def exportar_para_csv():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()
    cursor.execute("SELECT id, cidade, temperatura, velocidade_vento, condicao, data_coleta FROM registros_clima")
    linhas = cursor.fetchall()
    conexao.close()

    with open(CAMINHO_CSV, mode="w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(["id", "cidade", "temperatura", "velocidade_vento", "condicao", "data_coleta"])
        escritor.writerows(linhas)

def executar_etl():
    print("Iniciando rotina de ETL...")
    criar_banco()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    for cidade in CIDADES:
        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={cidade['lat']}&longitude={cidade['lon']}&current_weather=true"
        )
        resposta = requests.get(url, timeout=10)

        if resposta.status_code == 200:
            dados_brutos = resposta.json()
            clima_atual = dados_brutos["current_weather"]

            temp = float(clima_atual["temperature"])
            vento = float(clima_atual["windspeed"])
            condicao_texto = traduzir_clima(clima_atual["weathercode"])

            cursor.execute(
                """
                    INSERT INTO registros_clima (cidade, temperatura, velocidade_vento, condicao, data_coleta)
                    VALUES (?, ?, ?, ?, ?)
                """,
                (cidade["nome"], temp, vento, condicao_texto, agora),
            )

            print(f"[OK] {cidade['nome']}: {temp}°C | {condicao_texto} | Vento: {vento} km/h")
        else:
            print(
                f"[ERRO] Falha ao buscar dados de {cidade['nome']} (Status: {resposta.status_code})"
            )

    conexao.commit()
    conexao.close()
    exportar_para_csv()
    print("ETL finalizado com sucesso! Dados salvos em 'midia_parana.db'.")


if __name__ == "__main__":
    executar_etl()