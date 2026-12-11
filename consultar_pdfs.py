
import os
from dotenv import load_dotenv

from agno.agent import Agent
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.models.openai import OpenAIResponses
from agno.vectordb.chroma import ChromaDb

load_dotenv()

knowledge = Knowledge(
    name="Documentos do Secretario",
    description="Base de conhecimento dos documentos PDF.",
    vector_db=ChromaDb(
        collection="documentos_secretario",
        path="data/chromadb",
        persistent_client=True,
        embedder=OpenAIEmbedder(id="text-embedding-3-small"),
    ),
)

agente = Agent(
    name="Assistente de Documentos",
    model=OpenAIResponses(id="gpt-5.4-mini"),
    knowledge=knowledge,
    search_knowledge=True,
    instructions=[
        "Responda em português.",
        "Utilize os documentos indexados como fonte principal.",
        "Não invente informações que não estejam nos documentos.",
        "Quando possível, indique a seção ou página de onde veio a informação.",
    ],
    markdown=True,
)

print("Assistente de documentos iniciado!")
print("Digite 'sair' para encerrar.\n")

while True:
    pergunta = input("Você: ").strip()

    if pergunta.lower() == "sair":
        break

    if pergunta:
        agente.print_response(pergunta, stream=True)
