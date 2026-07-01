from .Role import Role
from GPT.ChatGPT import ChatGPT
import os

class Secretary(Role):
    """文本秘书角色，负责根据模板生成文本概要"""
    def __init__(self, model, template: str = None) -> None:
        super().__init__('Secretary.md', model)
        self.raw_prompt = self.role_prompt  # 保存原始提示词用于模板替换
        self.set_template(template if template is not None else self._get_default_template())

    def set_template(self, template: str) -> str:
        """设置文本概要模板"""
        self.role_prompt = self.raw_prompt.replace('${template}', template)

    def _get_default_template(self):
        """获取默认文本概要模板"""
        path = os.path.dirname(os.path.abspath(__file__))
        with open(f'{path}/prompt/Template.md', 'r', encoding='utf-8') as f:
            return f.read()


class SummaryWriter(Role):
    """内容摘要角色，负责生成文本内容摘要"""
    def __init__(self, model: ChatGPT) -> None:
        super().__init__('SummaryWriter.md', model)


class MinutesEditor(Role):
    """文本概要编辑角色，负责整理和编辑文本概要"""
    def __init__(self, model, template: str = None) -> None:
        super().__init__('MinutesEditor.md', model)
        self.raw_prompt = self.role_prompt
        self.set_template(template if template is not None else self._get_default_template())

    def set_template(self, template: str) -> str:
        """设置文本概要模板"""
        self.role_prompt = self.raw_prompt.replace('${template}', template)

    def _get_default_template(self):
        """获取默认文本概要模板"""
        path = os.path.dirname(os.path.abspath(__file__))
        with open(f'{path}/prompt/Template.md', 'r', encoding='utf-8') as f:
            return f.read()


class Translator(Role):
    """翻译角色，负责将文本从一种语言翻译成另一种语言"""
    def __init__(self, model: ChatGPT) -> None:
        super().__init__('Translator.md', model)

    def request(self, text: str) -> str:
        """调用父类的request方法进行翻译"""
        return super().request(text)