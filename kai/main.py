"""
main.py
-------
Interfaz de consola de Kai. Este módulo NO contiene lógica de IA: solo
un bucle input/print que delega todo el procesamiento a Agent.
"""

from agent import Agent
import prompts


def main() -> None:
    """Bucle principal de la interfaz de consola."""
    agent = Agent()
    print(prompts.WELCOME_MESSAGE)

    while True:
        try:
            user_text = input("\nVos: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{prompts.GOODBYE_MESSAGE}")
            break

        if not user_text:
            continue

        if user_text.lower() in {"salir", "exit", "quit", "chau"}:
            print(prompts.GOODBYE_MESSAGE)
            break

        response = agent.handle(user_text)
        print(f"Kai: {response}")


if __name__ == "__main__":
    main()
