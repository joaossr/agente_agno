
import sqlite3
import os
import time
import threading

from datetime import datetime

# Caminho do banco de dados
os.makedirs("data", exist_ok=True)

DB_PATH = "data/secretario.db"


# 1. Criar tabela de lembretes
def criar_tabela_lembretes():

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lembretes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            data_hora TEXT NOT NULL,
            status TEXT DEFAULT 'pendente'
        )
    """)

    conexao.commit()
    conexao.close()


criar_tabela_lembretes()


# 2. Cadastrar um lembrete
def criar_lembrete(
    titulo: str,
    data_hora: str
) -> str:
    """
    Cadastra um lembrete.

    Args:
        titulo: Descrição do lembrete.
        data_hora: Data e horário no formato AAAA-MM-DD HH:MM.
    """

    try:
        horario = datetime.strptime(
            data_hora,
            "%Y-%m-%d %H:%M"
        )

    except ValueError:
        return "Data inválida. Use AAAA-MM-DD HH:MM."

    if horario <= datetime.now():
        return "O lembrete precisa ser para uma data futura."

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO lembretes (titulo, data_hora)
        VALUES (?, ?)
    """, (titulo, data_hora))

    conexao.commit()

    lembrete_id = cursor.lastrowid

    conexao.close()

    return (
        f"Lembrete cadastrado! "
        f"ID: {lembrete_id} | "
        f"Data: {data_hora}"
    )


# 3. Listar lembretes
def listar_lembretes() -> str:
    """
    Lista todos os lembretes pendentes.
    """

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        SELECT id, titulo, data_hora
        FROM lembretes
        WHERE status = 'pendente'
        ORDER BY data_hora
    """)

    resultados = cursor.fetchall()

    conexao.close()

    if not resultados:
        return "Você não possui lembretes pendentes."

    resposta = "SEUS LEMBRETES:\n"

    for item in resultados:

        id, titulo, data_hora = item

        resposta += (
            f"\nID: {id}"
            f"\nDescrição: {titulo}"
            f"\nData: {data_hora}"
            "\n------------------"
        )

    return resposta


# 4. Verificar lembretes vencidos
def verificar_lembretes():

    agora = datetime.now().strftime(
        "%Y-%m-%d %H:%M"
    )

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        SELECT id, titulo, data_hora
        FROM lembretes
        WHERE status = 'pendente'
        AND data_hora <= ?
        ORDER BY data_hora
    """, (agora,))

    resultados = cursor.fetchall()

    for item in resultados:

        id, titulo, data_hora = item

        cursor.execute("""
            UPDATE lembretes
            SET status = 'concluido'
            WHERE id = ?
        """, (id,))

        conexao.commit()

        print("\n" + "=" * 45, flush=True)
        print("       LEMBRETE AUTOMÁTICO", flush=True)
        print("=" * 45, flush=True)
        print(f"Está na hora: {titulo}", flush=True)
        print(f"Horário programado: {data_hora}", flush=True)
        print("=" * 45 + "\n", flush=True)

    conexao.close()


# 5. Monitorar continuamente
def monitorar_lembretes():

    print("Monitor de lembretes iniciado.")

    while True:

        verificar_lembretes()

        time.sleep(10)


# 6. Iniciar o monitor em segundo plano
def iniciar_monitor():

    thread = threading.Thread(
        target=monitorar_lembretes,
        daemon=True
    )

    thread.start()
