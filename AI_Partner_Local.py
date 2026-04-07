import streamlit as st
import os
from openai import OpenAI
import json
from datetime import datetime

print("------------------->重新执行此文件，渲染展示页面")

# 设置页面配置项
st.set_page_config(
    page_title="AI 智能伴侣",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)

# 会话文件存储路径
SAVE_DIR = "chat_sessions"
if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_session" not in st.session_state:
    st.session_state.current_session = None

# 左侧侧边栏 - 伴侣信息区域
st.sidebar.subheader("伴侣的信息")
nick_name = st.sidebar.text_input("昵称", value="小甜甜")
Personality = st.sidebar.text_area("性格", value="水瓶座\n喜欢玩光与夜之恋\n喜欢玩光遇", height=150)

# 侧边栏分隔线
st.sidebar.divider()

# 会话管理区域
st.sidebar.subheader("💾 会话管理")

# 新建会话按钮
if st.sidebar.button("✨ 新建会话", use_container_width=True):
    st.session_state.messages = []
    st.session_state.current_session = None
    st.rerun()

# 保存当前会话按钮
if st.sidebar.button("💾 保存当前会话", use_container_width=True):
    if st.session_state.messages:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_name = f"会话_{timestamp}"

        first_msg = st.session_state.messages[0]["content"][:20]
        file_name = f"{timestamp}_{first_msg}.json"
        file_path = os.path.join(SAVE_DIR, file_name)

        session_data = {
            "name": session_name,
            "created_at": timestamp,
            "messages": st.session_state.messages,
            "nickname": nick_name,
            "personality": Personality
        }

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

        st.success(f"会话已保存：{file_name}")
        st.session_state.current_session = file_name
    else:
        st.warning("暂无聊天内容，无法保存")

# 侧边栏分隔线
st.sidebar.divider()

# 历史会话区域
st.sidebar.subheader("📜 历史会话")

# 获取所有历史会话文件
session_files = []
if os.path.exists(SAVE_DIR):
    session_files = [f for f in os.listdir(SAVE_DIR) if f.endswith(".json")]
    session_files.sort(reverse=True)

# 显示历史会话列表
if session_files:
    for session_file in session_files:
        file_path = os.path.join(SAVE_DIR, session_file)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                session_data = json.load(f)

            session_name = session_data.get("name", session_file)
            created_at = session_data.get("created_at", "未知时间")

            display_name = f"💬 {session_name.split('_')[1] if '_' in session_name else session_file[:15]}..."

            col1, col2 = st.sidebar.columns([4, 1])

            with col1:
                if st.button(display_name, key=f"load_{session_file}", use_container_width=True):
                    with open(file_path, "r", encoding="utf-8") as f:
                        loaded_data = json.load(f)

                    st.session_state.messages = loaded_data.get("messages", [])
                    st.session_state.current_session = session_file

                    if loaded_data.get("nickname"):
                        nick_name = loaded_data["nickname"]
                    if loaded_data.get("personality"):
                        Personality = loaded_data["personality"]

                    st.success(f"已加载：{session_name}")
                    st.rerun()

            with col2:
                if st.button("🗑️", key=f"del_{session_file}", help="删除此会话"):
                    os.remove(file_path)
                    st.success(f"已删除：{session_name}")

                    if st.session_state.get("current_session") == session_file:
                        st.session_state.messages = []
                        st.session_state.current_session = None

                    st.rerun()
        except Exception as e:
            st.sidebar.error(f"读取会话失败：{session_file}")
else:
    st.sidebar.info("暂无历史会话")

# 主页面区域
st.title("AI 智能伴侣")

# logo
st.logo("../Chapter Three/Resources/logo.png")

# 动态生成系统提示词（使用用户输入的伴侣信息）
system_prompt = f"""
    你叫{nick_name}，现在是用户的真实伴侣，请完全代入伴侣角色。：
    规则：
        1. 每次只回 1 条消息
        2. 禁止任何场景或状态描述性文字
        3. 匹配用户的语言
        4. 回复简短，一定要像微信聊天一样，这是最重要的一点
        5. 有需要的话可以用❤️🌸等 emoji 表情
        6. 用符合伴侣性格的方式对话
        7. 回复的内容，要充分体现伴侣的性格特征
    伴侣性格：
        {Personality}
    你必须严格遵守上述规则来回复用户。
"""

# 展示聊天信息
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

# 配置本地部署的 DeepSeek-R1:7B
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# chat_input 为聊天输入框
Prompt = st.chat_input("请倾诉")
if Prompt:
    st.chat_message("user").write(Prompt)
    print("----------->调用 AI 大模型，提示词：", Prompt)
    st.session_state.messages.append({"role": "user", "content": Prompt})

    try:
        response = client.chat.completions.create(
            model="deepseek-r1:7b",
            messages=[
                {"role": "system", "content": system_prompt},
                *st.session_state.messages,
            ],
            stream=True,
            temperature=0.7,
            max_tokens=2000,
        )

        print("<-----------AI 大模型开始流式输出：")

        full_response = ""

        with st.chat_message("assistant"):
            message_placeholder = st.empty()

            for chunk in response:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    message_placeholder.markdown(full_response + "▌")
                    print(content, end="", flush=True)

            message_placeholder.markdown(full_response)
            print("\n<-----------AI 大模型输出完成")

        st.session_state.messages.append({"role": "assistant", "content": full_response})

    except Exception as e:
        st.error(f"调用模型时出错：{str(e)}")
        print(f"错误详情：{e}")
