
import os
from dotenv import load_dotenv

from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reader.pdf_reader import PDFReader
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.vectordb.chroma import ChromaDb


# ==========================================
# 1. CARREGAR CONFIGURAÇÕES
# ==========================================

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY não encontrada no .env")


# ==========================================
# 2. CONFIGURAR O BANCO VETORIAL
# ==========================================

vector_db = ChromaDb(
    collection="documentos_secretario",
    path="data/chromadb",
    persistent_client=True,

    embedder=OpenAIEmbedder(
        id="text-embedding-3-small"
    )
)


# ==========================================
# 3. CRIAR A BASE DE CONHECIMENTO
# ==========================================

knowledge = Knowledge(
    name="Documentos do Secretario",
    description="Base de conhecimento dos documentos PDF do usuário.",
    vector_db=vector_db
)


# ==========================================
# 4. CONFIGURAR A LEITURA DOS PDFs
# ==========================================

reader = PDFReader(
    chunk_size=1000
)


# ==========================================
# 5. INDEXAR OS DOCUMENTOS
# ==========================================

def indexar_documentos():

    pasta_documentos = "documentos"

    if not os.path.exists(pasta_documentos):
        print("Pasta documentos não encontrada.")
        return

    arquivos = [
        arquivo
        for arquivo in os.listdir(pasta_documentos)
        if arquivo.lower().endswith(".pdf")
    ]

    if not arquivos:
        print("Nenhum PDF encontrado na pasta documentos.")
        return

    print(f"\nEncontrados {len(arquivos)} PDF(s).")

    for arquivo in arquivos:

        caminho = os.path.join(
            pasta_documentos,
            arquivo
        )

        print(f"\nIndexando: {arquivo}")

        try:

            knowledge.insert(
                path=caminho,
                reader=reader
            )

            print(f"Documento indexado: {arquivo}")

        except Exception as erro:

            print(f"Erro ao indexar {arquivo}: {erro}")

    print("\nProcesso de indexação finalizado!")


# ==========================================
# 6. EXECUTAR
# ==========================================

if __name__ == "__main__":
    indexar_documentos()
