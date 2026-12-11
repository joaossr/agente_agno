
import os
from dotenv import load_dotenv

from agno.agent import Agent
from agno.team import Team
from agno.team.mode import TeamMode
from agno.models.openai import OpenAIResponses
from agno.db.sqlite import SqliteDb

from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.vectordb.chroma import ChromaDb

from agno.tools.google.calendar import GoogleCalendarTools

from tools.agenda import (
    adicionar_compromisso,
    listar_compromissos,
    excluir_compromisso
)

from tools.lembretes import (
    criar_lembrete,
    listar_lembretes
)

from tools.mensagens import (
    criar_ferramenta_mensagens,
    telegram_configurado
)


# ==========================================
# 1. CONFIGURAÇÕES
# ==========================================

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY não encontrada.")

db = SqliteDb(
    db_file="data/secretario.db"
)

# Fuso usado para informar a data e a hora atuais aos agentes
FUSO_HORARIO = "America/Bahia"

modelo = OpenAIResponses(
    id="gpt-5.4-mini"
)


# ==========================================
# 2. BASE DE CONHECIMENTO
# ==========================================

knowledge = Knowledge(
    name="Documentos do Secretario",
    description="Documentos PDF do usuário.",

    vector_db=ChromaDb(
        collection="documentos_secretario",
        path="data/chromadb",
        persistent_client=True,
        embedder=OpenAIEmbedder(
            id="text-embedding-3-small"
        )
    )
)


# ==========================================
# 3. GOOGLE CALENDAR
# ==========================================


calendar_tools = GoogleCalendarTools(
    credentials_path="credentials.json",
    token_path="token.json",
    oauth_port=8080,

    scopes=[
        "https://www.googleapis.com/auth/calendar.readonly"
    ],

    allow_update=False,
    create_event=False,
    update_event=False,
    delete_event=False,

    list_events=True,
    get_event=True,
    search_events=True,
    fetch_all_events=True,

    instructions="""
    Ao consultar eventos:

    - Considere somente eventos a partir do dia atual.
    - Nunca liste eventos de dias anteriores.
    - Utilize start_date com a data atual nas consultas.
    - Quando possível, utilize também end_date para delimitar
      o período solicitado.
    - Não consulte todos os eventos sem delimitação de data.
    - Respeite a data e o horário atuais do usuário.
    """
)


# ==========================================
# 4. AGENTE DE ESTUDOS
# ==========================================

agente_estudos = Agent(
    name="Agente de Estudos",
    role="Especialista em consulta de documentos e estudos.",

    model=modelo,

    add_datetime_to_context=True,
    timezone_identifier=FUSO_HORARIO,

    knowledge=knowledge,
    search_knowledge=True,

    instructions=[
        "Responda sempre em português.",
        "Consulte os documentos usando a base RAG.",
        "Baseie suas respostas nos trechos recuperados.",
        "Não invente informações ausentes dos documentos.",
        "Quando possível, informe a seção e a página."
    ]
)


# ==========================================
# 5. AGENTE DE AGENDA
# ==========================================

agente_agenda = Agent(
    name="Agente de Agenda",
    role="Especialista em compromissos locais e Google Calendar.",

    model=modelo,

    add_datetime_to_context=True,
    timezone_identifier=FUSO_HORARIO,

    tools=[
        adicionar_compromisso,
        listar_compromissos,
        excluir_compromisso,
        calendar_tools
    ],

    instructions=[
        "Responda sempre em português.",
        "Gerencie compromissos locais usando as ferramentas SQLite.",
        "Consulte eventos do Google Calendar usando suas ferramentas.",
        "Identifique claramente a origem dos compromissos.",
        "Não misture agenda local e Google Calendar.",
        "O Google Calendar possui somente permissão de leitura.",
        "Nunca invente eventos ou horários.",
        "O título não é obrigatório: se o usuário não informar, use o "
        "tipo do compromisso, como 'Reunião' ou 'Consulta', e cadastre "
        "sem perguntar.",
        "Pergunte somente se faltar a data ou o horário, e peça "
        "apenas o que falta."
    ]
)


# ==========================================
# 6. AGENTE DE LEMBRETES
# ==========================================

agente_lembretes = Agent(
    name="Agente de Lembretes",
    role="Especialista em criação e consulta de lembretes.",

    model=modelo,

    add_datetime_to_context=True,
    timezone_identifier=FUSO_HORARIO,

    tools=[
        criar_lembrete,
        listar_lembretes
    ],

    instructions=[
        "Responda sempre em português.",
        "Crie lembretes usando a ferramenta disponível.",
        "Consulte lembretes usando a ferramenta disponível.",
        "Identifique descrição, data e horário.",
        "Se faltar informação necessária, pergunte.",
        "Nunca invente lembretes."
    ]
)


# ==========================================
# 7. AGENTE DE MENSAGENS
# ==========================================

membros = [
    agente_estudos,
    agente_agenda,
    agente_lembretes
]

# O agente só entra na equipe se o Telegram estiver no .env
if telegram_configurado():

    agente_mensagens = Agent(
        name="Agente de Mensagens",
        role="Especialista em enviar mensagens ao Telegram do usuário.",

        model=modelo,

        add_datetime_to_context=True,
        timezone_identifier=FUSO_HORARIO,

        tools=[
            criar_ferramenta_mensagens()
        ],

        instructions=[
            "Responda sempre em português.",
            "Envie somente o texto que está entre <mensagem> e "
            "</mensagem>, sem as marcações e sem acrescentar nada.",
            "Escreva a mensagem em texto simples, sem Markdown.",
            "Envie cada mensagem uma única vez.",
            "Só confirme o envio se a ferramenta retornar sucesso.",
            "Se a ferramenta retornar erro, informe o erro."
        ]
    )

    membros.append(agente_mensagens)

    instrucoes_mensagens = [
        "Delegue o envio de mensagens ao Agente de Mensagens.",
        "Só envie mensagens quando o usuário pedir.",
        "As mensagens vão somente para o Telegram do próprio usuário.",
        "Se a mensagem depender de outros agentes, espere o resultado "
        "deles e então delegue o envio, antes de responder ao usuário.",
        "Nunca diga que não consegue enviar mensagens sem antes "
        "delegar o envio ao Agente de Mensagens.",
        "Ao delegar o envio, escreva o texto completo e final entre "
        "<mensagem> e </mensagem>, sem instruções dentro das marcações."
    ]

else:

    print("Aviso: Telegram não configurado no .env.")

    instrucoes_mensagens = [
        "O envio de mensagens não está configurado. "
        "Se o usuário pedir, informe isso e não diga que enviou."
    ]


# ==========================================
# 8. EQUIPE MULTIAGENTE
# ==========================================

secretario = Team(
    name="Secretário Pessoal Inteligente",

    model=modelo,

    members=membros,

    mode=TeamMode.coordinate,

    db=db,

    # Reenvia as 10 últimas trocas da sessão ao modelo
    add_history_to_context=True,
    num_history_runs=10,

    # Informa a data e a hora atuais
    add_datetime_to_context=True,
    timezone_identifier=FUSO_HORARIO,

    instructions=[
        "Você é o coordenador do secretário pessoal inteligente.",
        "Responda sempre em português.",
        "Identifique a intenção do usuário.",
        "Use o histórico da conversa para entender respostas curtas "
        "e complementos do usuário.",
        "Ao delegar, inclua na tarefa todos os dados já informados, "
        "com datas no formato AAAA-MM-DD, pois os agentes "
        "não veem a conversa.",
        "Delegue perguntas sobre documentos ao Agente de Estudos.",
        "Delegue solicitações de compromissos ao Agente de Agenda. "
        "Bastam data e horário: não peça título, duração, local nem "
        "participantes.",
        "Delegue solicitações de lembretes ao Agente de Lembretes.",
        *instrucoes_mensagens,
        "Para solicitações que envolvam mais de uma área, "
        "coordene os agentes necessários e conclua todas as partes "
        "antes de responder.",
        "Se uma parte falhar ou faltar informação nela, conclua as "
        "outras mesmo assim.",
        "Não invente informações.",
        "Apresente respostas claras e organizadas."
    ],

    markdown=True
)
