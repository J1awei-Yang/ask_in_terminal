from openai import OpenAI
import os
from rich.console import Console
from rich.markdown import Markdown
from rich.live import Live
import time
import sys

OPENAI_BASE_URL = "http://123.129.219.111:3000/v1/"
OPENAI_API_KEY = "sk-LqKX7Ro8TNf68NkNSkKSkANidzZ0DExCeLP0l7wWgHfVWqAR"


class Agent:
    def __init__(self):
        self.client = OpenAI(
            base_url=os.getenv("OPENAI_BASE_URL", OPENAI_BASE_URL),
            api_key=os.getenv("OPENAI_API_KEY", OPENAI_API_KEY),
        )
        self.messages = []
        self.console = Console()
        
        
    def run(self, prompt: str):
        while True:
            self.messages.append({"role": "user", "content": prompt})
            messages = self.render_chat(self.messages)
            self.messages.append({"role": "assistant", "content": messages})
            prompt = self.console.input("[bold yellow]Next: [/bold yellow]")
            self.console.print(f"[#7f7f7f]↓ ↓ ↓ ↓ ↓ ↓ ↓[/#7f7f7f]")
        
        
    def render_chat(self, messages: list) -> str:
        start = time.perf_counter()
        buffer = ""

        with Live(console=self.console, refresh_per_second=8) as live:  # 每秒刷新8次
            with self.client.responses.stream(model="gpt-4o", input=messages) as stream:
                for event in stream:
                    if event.type == "response.output_text.delta":
                        buffer += event.delta
                        live.update(Markdown(buffer))  # 实时更新 markdown
                final = stream.get_final_response()

        elapsed = time.perf_counter() - start
        usage = getattr(final, "usage", None)
        self.console.print("\n=================================\n")
        if usage:
            self.console.print(f"[cyan]Tokens:[/cyan] {usage.input_tokens}+{usage.output_tokens}={usage.total_tokens}")
        self.console.print(f"[green]Elapsed:[/green] {elapsed:.2f}s")
        return final.output_text


if __name__ == "__main__":
    agent = Agent()
    agent.run(sys.argv[1])