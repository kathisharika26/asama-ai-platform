
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from hardware_assistant.hardware_tools import (
    run_hardware_command
)

load_dotenv()


def inspect_hardware(tool_name: str) -> str:
    """Inspect real Linux hardware information.

    Args:
        tool_name: One of cpu, memory, storage,
            disk_usage, gpu, system, usb, uptime.
    """
    return run_hardware_command(tool_name)


class HardwareAssistant:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing.")

        self.client = genai.Client(api_key=api_key)

        self.chat = self.client.chats.create(
            model=os.getenv(
                "GEMINI_MODEL",
                "gemini-3.5-flash-lite"
            ),
            config=types.GenerateContentConfig(
                tools=[inspect_hardware],
                temperature=0.2,
                system_instruction=(
                    "You are a Linux Hardware Assistant. "
                    "Answer questions about CPU, RAM, GPU, "
                    "storage, USB and system information. "
                    "Use the inspect_hardware tool to obtain "
                    "real hardware information. "
                    "Never invent hardware specifications. "
                    "Explain command failures clearly. "
                    "Support conversational follow-up questions. "
                    "Use only the provided read-only tool. "
                    "If running inside WSL, explain that "
                    "hardware information may be virtualized. "
                    "Keep answers clear and concise."
                )
            )
        )

    def ask(self, question: str) -> str:

        if not question.strip():
            return "Please enter a question."

        try:
            response = self.chat.send_message(question)

            return response.text or "No answer received."

        except Exception as error:
            return f"AI assistant error: {error}"
