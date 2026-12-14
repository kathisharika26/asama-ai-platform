

import platform
from hardware_assistant.ai_assistant import HardwareAssistant


def main():
    print("=" * 55)
    print("ASAMA AI - LINUX HARDWARE ASSISTANT")
    print("=" * 55)

    if platform.system() != "Linux":
        print("Please run this application on Linux.")
        return

    print("Ask me anything about your Linux hardware.")
    print("Type 'exit' to close the assistant.")

    try:
        assistant = HardwareAssistant()
    except Exception as error:
        print(f"Initialization failed: {error}")
        return

    while True:
        try:
            question = input("\nYou: ").strip()

            if question.lower() in ["exit", "quit"]:
                print("Thank you for using Asama AI!")
                break

            if not question:
                continue

            print("Analyzing your question...")
            answer = assistant.ask(question)
            print(f"\nAssistant: {answer}")

        except (KeyboardInterrupt, EOFError):
            print("\nAssistant closed.")
            break


if __name__ == "__main__":
    main()
