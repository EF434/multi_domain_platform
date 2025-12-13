from typing import List, Dict
from openai import OpenAI

class AIAssistant:
    """Wrapper around an AI/chat model."""

    def __init__(self, system_prompt: str = "You are a helpful assistant.", model: str = "gpt-4o"):
        self._system_prompt = system_prompt
        self._model = model
        self._history: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
    
    def set_system_prompt(self, prompt: str):
        self._system_prompt = prompt
        self.clear_history()  # reset chat with new prompt

    def send_message(self, user_message: str, client: OpenAI, temperature: float = 1.0):
        """Send message to OpenAI and stream reply."""
        self._history.append({"role": "user", "content": user_message})
        full_reply = ""

        # Real OpenAI API call
        completion = client.chat.completions.create(
            model=self._model,
            messages=self._history,
            temperature=temperature,
            stream=True
        )

        for chunk in completion:
            delta = chunk.choices[0].delta
            if delta.content:
                full_reply += delta.content

        self._history.append({"role": "assistant", "content": full_reply})
        return full_reply

    def get_history(self) -> List[Dict[str, str]]:
        return self._history

    def clear_history(self):
        self._history = [{"role": "system", "content": self._system_prompt}]
