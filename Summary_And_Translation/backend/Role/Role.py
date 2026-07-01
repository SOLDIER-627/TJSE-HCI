from GPT.ChatGPT import ChatGPT
import os

class Role:
    """基础角色类，用于定义AI在对话中的角色和行为"""
    def __init__(self, role_file: str, model: ChatGPT) -> None:
        self.model = model
        self.role_prompt = self._read_role_prompt(role_file)

    def _read_role_prompt(self, role_file):
        """从文件读取角色提示词"""
        # 获取当前脚本所在目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        prompt_path = os.path.join(current_dir, 'prompt', role_file)
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()

    def request(self, text: str):
        """使用角色提示词向模型请求回复"""
        return self.model.request(text, self.role_prompt)