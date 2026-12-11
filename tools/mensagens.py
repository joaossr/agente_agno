
import json
import os

from agno.tools.telegram import TelegramTools

# O Telegram aceita no máximo 4096 caracteres por mensagem
LIMITE_CARACTERES = 4000


# 1. Verificar se o Telegram foi configurado no .env
def telegram_configurado() -> bool:

    return bool(
        os.getenv("TELEGRAM_TOKEN")
        and os.getenv("TELEGRAM_CHAT_ID")
    )


# 2. Ferramenta de mensagens baseada na TelegramTools do Agno
class MensagensTelegram(TelegramTools):

    def send_message(self, message: str) -> str:
        """
        Envia uma mensagem de texto ao Telegram do usuário.

        Args:
            message: Texto completo da mensagem, sem Markdown.
        """

        texto = message.strip()

        if not texto:
            return json.dumps(
                {"status": "error", "message": "A mensagem está vazia."},
                ensure_ascii=False
            )

        # Textos longos são divididos em várias mensagens
        partes = [
            texto[inicio:inicio + LIMITE_CARACTERES]
            for inicio in range(0, len(texto), LIMITE_CARACTERES)
        ]

        for numero, parte in enumerate(partes, start=1):

            try:
                resultado = json.loads(super().send_message(parte))

            except Exception as erro:
                # Não devolvemos o texto do erro: em falhas de rede
                # ele pode conter o token do bot.
                resultado = {
                    "status": "error",
                    "message": f"Falha de conexão ({type(erro).__name__})."
                }

            if resultado.get("status") != "success":
                resultado["partes_enviadas"] = numero - 1
                resultado["total_partes"] = len(partes)
                return json.dumps(resultado, ensure_ascii=False)

        return json.dumps(
            {"status": "success", "partes_enviadas": len(partes)}
        )


# 3. Criar a ferramenta
def criar_ferramenta_mensagens() -> MensagensTelegram:

    return MensagensTelegram(
        token=os.getenv("TELEGRAM_TOKEN"),
        chat_id=os.getenv("TELEGRAM_CHAT_ID")
    )
