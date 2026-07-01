from openai import OpenAI, APIConnectionError, RateLimitError
import time


class ChatGPT:
    def __init__(self, api_key: str, model='gpt-3.5-turbo', try_times=5, base_url="https://api.nengyongai.com/v1"):
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model
        self.try_times = try_times
        self.base_url = base_url

    def request(self, text: str, role: str):
        for _ in range(self.try_times):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {'role': 'system', 'content': role},
                        {'role': 'user', 'content': text}
                    ]
                )
                return response.choices[0].message.content
            except (RateLimitError, APIConnectionError) as e:
                print(f'Retrying... Error: {e}')
                time.sleep(5)
        raise ConnectionError("API请求失败")


class OpenAIConnectError(Exception):
    pass