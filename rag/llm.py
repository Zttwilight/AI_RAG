import dashscope
from dashscope import Generation

from rag.config import DASHSCOPE_API_KEY, QWEN_MODEL
from rag.prompts import SYSTEM_PROMPT, build_user_prompt


class QwenLLM:
    def __init__(self, api_key: str = DASHSCOPE_API_KEY, model: str = QWEN_MODEL):
        if not api_key:
            raise ValueError("DASHSCOPE_API_KEY 未配置，请在 .env 中设置")
        dashscope.api_key = api_key
        self.model = model

    def generate(self, context: str, question: str) -> str:
        user_prompt = build_user_prompt(context, question)
        response = Generation.call(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            result_format="message",
            max_tokens=1024,
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"DashScope 调用失败: {response.code} - {response.message}"
            )

        return response.output.choices[0].message.content
