
#João Pedro Silva Sá Ribeiro
#2020113711

import uuid

from agentes import secretario
from tools.lembretes import iniciar_monitor


# ==========================================
# 1. IDENTIFICAR A SESSÃO
# ==========================================

SESSION_ID = "conversa-principal"
USER_ID = "usuario-principal"


# ==========================================
# 2. INICIAR O PROGRAMA
# ==========================================

print("=" * 45)
print("       MEU SECRETÁRIO INTELIGENTE")
print("=" * 45)

print("Digite 'sair' para encerrar.")
print("Digite 'limpar' para iniciar uma nova conversa.")

iniciar_monitor()


# ==========================================
# 3. LOOP DE CONVERSAÇÃO
# ==========================================

while True:

    mensagem = input("\nVocê: ").strip()

    if not mensagem:
        continue

    if mensagem.lower() in ["sair", "exit", "quit"]:
        print("\nSecretário: Até logo!")
        break

    if mensagem.lower() == "limpar":
        SESSION_ID = "nova-conversa-" + str(uuid.uuid4())
        print("\nNova conversa iniciada!")
        continue

    try:
        print("\nSecretário:")

        secretario.print_response(
            mensagem,
            user_id=USER_ID,
            session_id=SESSION_ID,
            stream=True
        )

    except Exception as erro:
        print("\nErro ao consultar o secretário:")
        print(erro)
