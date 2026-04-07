import streamlit as st
import os
from openai import OpenAI
import json
from datetime import datetime
from pathlib import Path

# 配置常量
SESSIONS_DIR = "sessions"
DEFAULT_NICKNAME = "小甜甜"
DEFAULT_PERSONALITY = "温柔体贴，善解人意"
LOGO_PATH = "../Chapter Three/Resources/logo.png"


def save_session():
    """保存当前会话到文件"""
    if not st.session_state.current_session:
        return

    session_data = {
        "nick_name": st.session_state.nick_name,
        "Personality": st.session_state.Personality,
        "current_session": st.session_state.current_session,
        "messages": st.session_state.messages,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # 确保目录存在
    sessions_path = Path(SESSIONS_DIR)
    sessions_path.mkdir(exist_ok=True)

    # 保存会话数据
    file_path = sessions_path / f"{st.session_state.current_session}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)


def generate_session_name():
    """生成会话的唯一标识符"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def load_sessions():
    """加载所有历史会话"""
    sessions_list = []
    sessions_path = Path(SESSIONS_DIR)

    if sessions_path.exists():
        # 按修改时间排序，最新的在前
        files = sorted(
            sessions_path.glob("*.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )
        for file_path in files:
            sessions_list.append(file_path.stem)

    return sessions_list


def load_session_data(session_name):
    """加载指定会话的数据"""
    file_path = Path(SESSIONS_DIR) / f"{session_name}.json"
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def delete_session(session_name):
    """删除指定会话"""
    file_path = Path(SESSIONS_DIR) / f"{session_name}.json"
    if file_path.exists():
        file_path.unlink()
        return True
    return False


def create_new_session():
    """创建新会话"""
    save_session()
    st.session_state.messages = []
    st.session_state.current_session = generate_session_name()
    st.session_state.nick_name = DEFAULT_NICKNAME
    st.session_state.Personality = DEFAULT_PERSONALITY
    save_session()


def get_system_prompt():
    """生成系统提示词"""
    return f"""
你叫{st.session_state.nick_name}，现在是用户的真实伴侣，请完全代入伴侣角色。：
规则：
    1. 每次只回 1 条消息
    2. 禁止任何场景或状态描述性文字
    3. 匹配用户的语言
    4. 回复简短，像微信聊天一样
    5. 有需要的话可以用❤️🌸等 emoji 表情
    6. 用符合伴侣性格的方式对话
    7. 回复的内容，要充分体现伴侣的性格特征
伴侣性格：
    {st.session_state.Personality}
你必须严格遵守上述规则来回复用户。
    """.strip()


def initialize_client():
    """初始化 AI 客户端"""
    api_key = os.environ.get('DEEPSEEK_API_KEY')
    if not api_key:
        st.error("❌ 未找到 DEEPSEEK_API_KEY 环境变量，请设置后再使用")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def render_chat_messages():
    """渲染聊天信息"""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])


def handle_user_input(client):
    """处理用户输入"""
    prompt = st.chat_input("请倾诉...")

    if prompt:
        # 展示用户消息
        st.chat_message("user").write(prompt)

        # 保存到会话
        st.session_state.messages.append({"role": "user", "content": prompt})

        # 调用 AI 模型
        try:
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": get_system_prompt()},
                    *st.session_state.messages,
                ],
                stream=True,
                temperature=0.7,  # 增加创造性
                max_tokens=500  # 限制回复长度
            )

            # 流式输出
            response_container = st.empty()
            full_response = ""

            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                for chunk in response:
                    if chunk.choices[0].delta.content is not None:
                        content = chunk.choices[0].delta.content
                        full_response += content
                        message_placeholder.markdown(full_response + "▌")

                message_placeholder.markdown(full_response)

            # 保存 AI 回复
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            save_session()

        except Exception as e:
            st.error(f"❌ 调用 AI 失败：{str(e)}")
            # 移除失败的用户消息
            st.session_state.messages.pop()


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.subheader("⚙️ AI 控制面板")

        # 新建会话按钮
        if st.button("➕ 新建会话", width="stretch", icon="✨"):
            create_new_session()
            st.rerun()

        # 会话历史
        st.divider()
        st.subheader("📜 会话历史")
        session_list = load_sessions()

        if not session_list:
            st.info("暂无历史会话")
        else:
            for session in session_list:
                cols = st.columns([4, 1])
                with cols[0]:
                    # 显示会话名称（截断过长的）
                    display_name = session.replace("_", " ")
                    if len(display_name) > 20:
                        display_name = display_name[:17] + "..."

                    if st.button(display_name, icon="💌", key=f"load_{session}", help=session):
                        session_data = load_session_data(session)
                        if session_data:
                            st.session_state.current_session = session_data["current_session"]
                            st.session_state.messages = session_data["messages"]
                            st.session_state.nick_name = session_data["nick_name"]
                            st.session_state.Personality = session_data["Personality"]
                            st.rerun()

                with cols[1]:
                    if st.button("❌", key=f"delete_{session}", help="删除此会话"):
                        if delete_session(session):
                            # 如果删除的是当前会话，清空状态
                            if session == st.session_state.current_session:
                                st.session_state.messages = []
                                st.session_state.current_session = generate_session_name()
                            st.rerun()

        # 伴侣信息设置
        st.divider()
        st.subheader("💑 伴侣信息")

        # 实时监听输入变化
        nick_name = st.text_input(
            "昵称",
            placeholder="请输入昵称",
            value=st.session_state.nick_name,
            key="nick_input"
        )

        Personality = st.text_area(
            "性格",
            placeholder="请输入性格特征",
            value=st.session_state.Personality,
            height=100,
            key="personality_input"
        )

        # 检测变化并保存
        if nick_name != st.session_state.nick_name:
            st.session_state.nick_name = nick_name
            save_session()
            st.toast(f"✅ 昵称已更新为：{nick_name}")

        if Personality != st.session_state.Personality:
            st.session_state.Personality = Personality
            save_session()
            st.toast(f"✅ 性格已更新")


def render_main_page():
    """渲染主页面"""
    # 页面配置
    st.set_page_config(
        page_title="AI 智能伴侣",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # 标题和 logo
    st.title("🤖 AI 智能伴侣")
    if os.path.exists(LOGO_PATH):
        st.logo(LOGO_PATH)

    # 显示当前伴侣信息
    col1, col2 = st.columns([3, 1])
    with col1:
        st.caption(f"当前伴侣：{st.session_state.nick_name}")
    with col2:
        st.caption(f"会话：{st.session_state.current_session}")

    st.divider()

    # 渲染聊天信息
    render_chat_messages()

    # 初始化客户端并处理输入
    client = initialize_client()
    handle_user_input(client)


# 主程序入口
if __name__ == "__main__":
    # 初始化 session state
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "nick_name" not in st.session_state:
        st.session_state.nick_name = DEFAULT_NICKNAME

    if "Personality" not in st.session_state:
        st.session_state.Personality = DEFAULT_PERSONALITY

    if "current_session" not in st.session_state:
        st.session_state.current_session = generate_session_name()
        save_session()

    # 渲染页面
    render_sidebar()
    render_main_page()
