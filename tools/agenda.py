
import sqlite3
import os

# Caminho do banco de dados
os.makedirs("data", exist_ok=True)

DB_PATH = "data/secretario.db"


# 1. Criar a tabela de compromissos
def criar_tabela():
    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS compromissos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            data TEXT NOT NULL,
            horario TEXT NOT NULL,
            descricao TEXT
        )
    """)

    conexao.commit()
    conexao.close()


# Criamos a tabela quando o módulo é carregado
criar_tabela()


# 2. Adicionar compromisso
def adicionar_compromisso(
    titulo: str,
    data: str,
    horario: str,
    descricao: str = ""
) -> str:
    """
    Adiciona um compromisso à agenda.

    Args:
        titulo: Nome do compromisso.
        data: Data no formato AAAA-MM-DD.
        horario: Horário no formato HH:MM.
        descricao: Descrição opcional.
    """

    conexao = sqlite3.connect(DB_PATH)
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO compromissos
        (titulo, data, horario, descricao)
        VALUES (?, ?, ?, ?)
    """, (titulo, data, horario, descricao))

    conexao.commit()

    compromisso_id = cursor.lastrowid

    conexao.close()

    return (
        f"Compromisso cadastrado com sucesso! "
        f"ID: {compromisso_id}"
    )


# 3. Listar compromissos
def listar_compromissos() -> str:
    """
    Consulta todos os compromissos cadastrados.
    """

    conexao = sqlite3.connect(DB_PATH)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT id, titulo, data, horario, descricao
        FROM compromissos
        ORDER BY data, horario
    """)

    resultados = cursor.fetchall()

    conexao.close()

    if not resultados:
        return "Sua agenda está vazia."

    resposta = "COMPROMISSOS CADASTRADOS:\n"

    for item in resultados:

        id, titulo, data, horario, descricao = item

        resposta += (
            f"\nID: {id}"
            f"\nTítulo: {titulo}"
            f"\nData: {data}"
            f"\nHorário: {horario}"
            f"\nDescrição: {descricao or 'Sem descrição'}"
            "\n------------------------"
        )

    return resposta


# 4. Excluir compromisso
def excluir_compromisso(id: int) -> str:
    """
    Exclui um compromisso utilizando seu ID.

    Args:
        id: Identificador do compromisso.
    """

    conexao = sqlite3.connect(DB_PATH)
    cursor = conexao.cursor()

    cursor.execute(
        "DELETE FROM compromissos WHERE id = ?",
        (id,)
    )

    excluidos = cursor.rowcount

    conexao.commit()
    conexao.close()

    if excluidos == 0:
        return f"Nenhum compromisso encontrado com ID {id}."

    return f"Compromisso {id} excluído com sucesso."
