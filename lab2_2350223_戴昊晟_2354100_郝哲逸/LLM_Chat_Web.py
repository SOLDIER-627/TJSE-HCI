import os
import time
import gradio as gr
import openai
from typing import Dict, List
import tempfile

# ================= 配置区域 =================
MODEL_CONFIG = {
    # 用os库优先从环境变量读取，否则使用默认值
    # 通义千问
    "Qwen": {
        "api_key": os.getenv("QWEN_API_KEY", "sk-667eb4d069424ecbbd24c19b44fc5f32"),
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model_name": "qwen-turbo"
    },
    # 文心一言
    "ERNIE": {
        "api_key": os.getenv("ERNIE_API_KEY",
                             "bce-v3/ALTAK-6nS6ATIr9PUWSOnZWjAn5/fcccaab611188a339246748a13c803c99fe64caf"),
        "base_url": "https://qianfan.baidubce.com/v2",
        "model_name": "ernie-4.0-turbo-8k"
    },
    # Moonshot
    "Moonshot": {
        "api_key": os.getenv("MOONSHOT_API_KEY", "sk-CoXsoYPoiK9SxwLb58PZiWw3KqObnMDLoo3Etwnrd5sMWzMR"),
        "base_url": "https://api.moonshot.cn/v1",
        "model_name": "moonshot-v1-8k"
    }
}

# ================= 核心功能 =================
class ChatManager:
    """
    对话会话管理类:
    1.创建和管理多个对话会话
    2.实现对话记忆（将文本储存）
    3.管理当前活动会话
    """
    def __init__(self):
        # 存储所有会话的字典
        self.sessions = {}
        # 当前活动会话ID
        self.current_session = None
    def create_session(self, model_name: str) -> str:
        """
        创建新会话
        :param model_name: 使用的模型名称
        :return: 新创建的会话ID
        """
        # 使用时间戳生成唯一会话ID
        session_id = f"session_{int(time.time())}"
        self.sessions[session_id] = {
            "messages": [],  # 对话消息历史
            "model": model_name,  # 使用的模型
            "temperature": 1.0,  # 默认温度值
            "title": f"新对话-{time.strftime('%Y-%m-%d %H:%M')}"  # 会话标题
        }
        self.current_session = session_id
        return session_id
    def get_session(self, session_id: str) -> Dict:
        """
        获取指定会话的数据
        :param session_id: 会话ID
        :return: 会话数据字典
        """
        return self.sessions.get(session_id)
    def update_session_title(self, session_id: str, user_input: str) -> None:
        """
        基于用户第一条消息给会话一个标题
        :param session_id: 会话ID
        :param user_input: 用户输入内容
        """
        if len(user_input) > 15:
            user_input = user_input[:15] + "..."  # 标题截断处理
        self.sessions[session_id]["title"] = user_input

# 初始化对话管理器
chat_mgr = ChatManager()

# ================= 业务逻辑 =================
def get_client(model_name: str):
    """
    获取对应模型的OpenAI客户端
    :param model_name: 模型名称(Qwen/ERNIE/Moonshot)
    :return: OpenAI客户端实例
    """
    cfg = MODEL_CONFIG[model_name]
    return openai.OpenAI(
        api_key=cfg["api_key"],
        base_url=cfg["base_url"]
    )

def model_predict(model_name: str, messages: List[Dict], temperature: float) -> str:
    """
    调用模型API生成回复
    :param model_name: 模型名称
    :param messages: 消息历史列表
    :param temperature: 温度参数(0-1)
    :return: 模型生成的回复内容或错误信息
    """
    try:
        client = get_client(model_name)
        # 调用模型API，将历史+新消息一起发送给AI
        response = client.chat.completions.create(
            model=MODEL_CONFIG[model_name]["model_name"],
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    except Exception as e:
        # 错误处理
        return f"错误：{str(e)}"


def export_markdown(session_id: str):
    """
    将指定会话导出为Markdown格式文件。
    :param session_id: 会话ID，通过此ID获取对应会话的数据
    :return: 导出的Markdown文件路径，如果会话不存在则返回None
    """
    # 获取会话数据
    session = chat_mgr.get_session(session_id)
    if not session:
        # 如果会话不存在，返回None
        return None
    # 初始化Markdown内容，包含会话标题
    md_lines = [f"# 会话导出 - {session['title']}"]
    # 遍历消息历史，将每条消息按“角色：内容”格式转换成Markdown
    for msg in session["messages"]:
        role = "用户" if msg["role"] == "user" else "AI_Chat"  # 判断消息的角色
        md_lines.append(f"**{role}：**\n{msg['content']}\n")
    # 将所有行拼接成完整的Markdown文本
    md_content = "\n\n".join(md_lines)
    # 保存Markdown内容到临时文件
    with tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix=".md", encoding="utf-8") as f:
        f.write(md_content)  # 写入Markdown内容
        temp_path = f.name  # 获取文件路径
    # 返回保存的文件路径
    return temp_path

# ================= Gradio构建HCI界面 =================
def create_ui():
    """
    构建Gradio用户界面
    :return: Gradio Blocks实例
    """
    # 自定义CSS样式
    custom_css = """
    .session-list { 
        max-height: 600px; 
        overflow-y: auto !important;
        border-radius: 8px;
        background-color: #f9f9f9;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
        padding: 1em;
    }
    .session-btn { 
        text-align: left !important; 
        margin: 0.5em 0 !important; 
        padding: 0.6em 1em;
        border-radius: 5px;
        background-color: #ffffff;
        border: 1px solid #ddd;
        font-size: 1.1em;
        cursor: pointer;
        transition: background-color 0.3s ease, transform 0.2s ease;
    }
    .session-btn:hover {
        background-color: #e0f7fa;
        transform: scale(1.05);
    }
    .session-btn.active { 
        background: #80deea !important; 
        font-weight: bold; 
        border: 2px solid #00838f;
    }
    """

    # 创建主界面
    with gr.Blocks(
            title="LLM调用可视化页面",
            css=custom_css,
            # 选择主题，并调整字体
            theme=gr.themes.Soft(
                font=[gr.themes.GoogleFont("Noto Sans SC"), "sans-serif"],
                font_mono=["Roboto Mono", "monospace"]
            )
    ) as demo:
        # 状态变量 - 存储当前会话ID
        current_session = gr.State()

        # === 布局设计 ===
        with gr.Row():
            # ----- 左侧边栏 -----
            with gr.Column(scale=2, min_width=250):
                gr.Markdown("### 历史对话")

                # 会话列表
                with gr.Column(elem_classes="session-list"):
                    session_btns = gr.Radio(
                        label="会话列表",
                        choices=[],  # 初始为空
                        elem_id="session_radio",
                        interactive=True,
                        show_label=False,
                        elem_classes="session-list"
                    )

                # 操作按钮行
                with gr.Row():
                    new_btn = gr.Button("新建对话", variant="secondary")
                    del_btn = gr.Button("删除当前", variant="stop")

                # 模型选择下拉框
                model_dropdown = gr.Dropdown(
                    label="选择模型",
                    choices=list(MODEL_CONFIG.keys()),  # 从配置自动生成选项
                    value=list(MODEL_CONFIG.keys())[0]  # 默认第一个模型
                )

                # 温度调节滑块，设置成0-1是因为文心一言不支持2
                temp_slider = gr.Slider(
                    label="Temperature (0=保守, 1=创意)",
                    minimum=0,
                    maximum=1,
                    step=0.1,
                    value=1.0  # 默认值
                )

                # 使用说明
                gr.Markdown("""
                ### 使用说明
                1. 新建对话并选择模型
                2. 调整Temperature参数改变模型输出
                3. 在右侧聊天框输入
                4. 将对话导出为Markdown文件，在右下角保存下载
                5. 点击会话标题可继续历史对话
                """)

            # ----- 右侧主面板 -----
            with gr.Column(scale=5):
                # 聊天机器人界面
                chatbot = gr.Chatbot(
                    height=600,  # 固定高度
                    show_copy_button=True,  # 显示复制按钮
                    avatar_images=(
                        "assets/user.jpg",  # 用户头像
                        "assets/bot.jpg"  # AI头像
                    ),
                    type="messages"  # 使用OpenAI风格的消息格式
                )

                # 输入区域
                with gr.Row():
                    msg_input = gr.Textbox(
                        placeholder="输入消息...",
                        show_label=False,
                        container=False,
                        scale=8,  # 占据8/9宽度
                        autofocus=True  # 自动聚焦
                    )
                    submit_btn = gr.Button("发送", variant="primary", scale=1)  # 占据1/9宽度

                # 操作按钮
                with gr.Row():
                    clear_btn = gr.Button("清空当前对话")
                    export_btn = gr.Button("导出对话为 Markdown")


        # ================= 事件处理函数 =================
        def init_new_session(model_name: str):
            """
            初始化新会话
            :param model_name: 选择的模型名称
            :return: 更新后的组件状态
            """
            session_id = chat_mgr.create_session(model_name)
            # 生成会话列表选项 (标题, ID)
            sessions = [(v["title"], k) for k, v in chat_mgr.sessions.items()]
            return {
                current_session: session_id,  # 设置当前会话
                session_btns: gr.update(choices=sessions, value=session_id),  # 更新会话列表
                chatbot: []  # 清空聊天记录
            }

        def load_session(session_id: str):
            """
            加载历史会话
            :param session_id: 要加载的会话ID
            :return: 更新后的组件状态
            """
            session = chat_mgr.get_session(session_id)
            if not session:
                return gr.update(), gr.update(), gr.update()

            # 构建聊天历史
            chat_history = []
            for msg in session["messages"]:
                chat_history.append({"role": msg["role"], "content": msg["content"]})

            return {
                chatbot: chat_history,  # 更新聊天记录
                model_dropdown: session["model"],  # 更新模型选择
                temp_slider: session["temperature"]  # 更新温度值
            }

        def generate_response(message: str, session_id: str, model_name: str, temperature: float):
            """
            生成模型响应
            :param message: 用户输入消息
            :param session_id: 当前会话ID
            :param model_name: 模型名称
            :param temperature: 温度值
            :return: 更新后的组件状态
            """
            if not message or not session_id:
                return gr.update(), gr.update(), gr.update()

            session = chat_mgr.get_session(session_id)
            if not session:
                return gr.update(), gr.update(), gr.update()

            # 如果是第一条消息，更新会话标题
            if len(session["messages"]) == 0:
                chat_mgr.update_session_title(session_id, message)
            # 添加用户消息到历史
            session["messages"].append({"role": "user", "content": message})
            # 调用模型生成回复
            response = model_predict(model_name, session["messages"], temperature)
            # 添加AI回复到历史
            session["messages"].append({"role": "assistant", "content": response})
            # 更新会话列表选项
            sessions = [(v["title"], k) for k, v in chat_mgr.sessions.items()]
            # 构建完整的聊天历史
            chat_history = []
            for msg in session["messages"]:
                chat_history.append({"role": msg["role"], "content": msg["content"]})
            return {
                chatbot: chat_history,  # 更新聊天记录显示
                session_btns: gr.update(choices=sessions, value=session_id),  # 更新会话列表
                msg_input: ""  # 清空输入框
            }


        # ================= 事件绑定 =================
        # 新建对话按钮
        new_btn.click(
            init_new_session,
            inputs=[model_dropdown],  # 输入: 当前选择的模型
            outputs=[current_session, session_btns, chatbot]  # 输出: 会话状态、会话列表、聊天记录
        )
        # 会话选择变化
        session_btns.change(
            load_session,
            inputs=[session_btns],  # 输入: 选择的会话ID
            outputs=[chatbot, model_dropdown, temp_slider]  # 输出: 聊天记录、模型选择、温度值
        )
        # 消息提交(回车)
        msg_input.submit(
            generate_response,
            inputs=[msg_input, current_session, model_dropdown, temp_slider],  # 输入: 消息、会话、模型、温度
            outputs=[chatbot, session_btns, msg_input]  # 输出: 聊天记录、会话列表、输入框
        )
        # 发送按钮
        submit_btn.click(
            generate_response,
            inputs=[msg_input, current_session, model_dropdown, temp_slider],
            outputs=[chatbot, session_btns, msg_input]
        )
        # 清空当前对话
        clear_btn.click(
            lambda: [],  # 返回空列表清空聊天记录
            outputs=[chatbot]
        )
        # 删除当前会话
        def delete_session(session_id: str):
            if session_id and session_id in chat_mgr.sessions:
                del chat_mgr.sessions[session_id]
            # 更新会话列表
            sessions = [(v["title"], k) for k, v in chat_mgr.sessions.items()]
            return None, [], gr.update(choices=sessions, value=None)
        del_btn.click(
            delete_session,
            inputs=[current_session],
            outputs=[current_session, chatbot, session_btns]
        )
        export_btn.click(
            export_markdown,
            inputs=[current_session],
            outputs=[gr.File(label="点击下载导出的 Markdown 文件")]
        )
    return demo

# ================= 应用启动 =================
if __name__ == "__main__":
    # 创建界面
    demo = create_ui()
    # 启动应用
    demo.launch(
        server_name="localhost",
        server_port=7860,
        share=False,  # 不生成公开链接
        # 这是网页图标，但是不知道为什么显示不出来
        favicon_path="assets/favicon.ico" if os.path.exists("assets/favicon.ico") else None
    )