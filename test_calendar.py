
from dotenv import load_dotenv

from agno.agent import Agent
from agno.models.openai import OpenAIResponses
from agno.tools.google.calendar import GoogleCalendarTools

# Carrega as variáveis do .env
load_dotenv()

# Configura o Google Calendar
calendar = GoogleCalendarTools(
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
)

# Cria o agente
agent = Agent(
    name="Google Calendar Assistant",

    model=OpenAIResponses(
        id="gpt-5.4-mini"
    ),

    tools=[calendar],

    add_datetime_to_context=True,

    instructions=[
        "Você é um assistente pessoal de agenda.",
        "Responda sempre em português.",
        "Consulte o Google Calendar para responder.",
        "Não invente compromissos.",
        "Neste teste, apenas consulte eventos.",
        "Nunca tente criar, editar ou excluir eventos."
    ],

    markdown=True
)

# Executa o teste
agent.print_response(
    "Liste meus próximos 5 compromissos.",
    stream=True
)
