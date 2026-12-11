
import os
from dotenv import load_dotenv

from telebot import TeleBot

from tools.mensagens import (
    criar_ferramenta_mensagens,
    telegram_configurado
)


# ==========================================
# 1. DESCOBRIR O CHAT ID
# ==========================================

def mostrar_chat_id(token):

    atualizacoes = TeleBot(token).get_updates(timeout=5)

    conversas = {
        item.message.chat.id: (
            item.message.chat.first_name or item.message.chat.title
        )
        for item in atualizacoes
        if item.message
    }

    if not conversas:
        print("Nenhuma mensagem encontrada.")
        print("Envie um 'oi' ao seu bot no Telegram e rode de novo.")
        return

    print("Copie o número da sua conversa para o .env:\n")

    for chat_id, nome in conversas.items():
        print(f"TELEGRAM_CHAT_ID={chat_id}   ({nome})")


# ==========================================
# 2. ENVIAR MENSAGEM DE TESTE
# ==========================================

def enviar_teste():

    print("Enviando mensagem de teste...")

    resultado = criar_ferramenta_mensagens().send_message(
        "Teste do Secretário Inteligente: o Telegram está funcionando!"
    )

    print(f"Resultado: {resultado}")


# ==========================================
# 3. EXECUTAR
# ==========================================

if __name__ == "__main__":

    load_dotenv()

    token = os.getenv("TELEGRAM_TOKEN")

    try:

        if not token:
            print("Preencha TELEGRAM_TOKEN no arquivo .env.")

        elif telegram_configurado():
            enviar_teste()

        else:
            mostrar_chat_id(token)

    except Exception as erro:
        # O texto do erro pode conter o token, por isso não é exibido
        print(f"Não foi possível acessar o Telegram ({type(erro).__name__}).")
        print("Confira o token no .env e a sua internet.")
