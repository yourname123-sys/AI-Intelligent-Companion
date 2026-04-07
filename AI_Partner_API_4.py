import streamlit as st
import os
from openai import OpenAI
import json
#json是软件开发人员最常用的一种数据格式
from datetime import datetime


#保存会话信息的函数
def save_session():
    # 保存当前会话
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "Personality": st.session_state.Personality,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }

        # 创建一个文件夹，如果文件夹不存在，则创建一个
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        # 保存会话数据
        with open(f"sessions/{st.session_state.current_session}.json","w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)  # 将会话数据保存到文件中

#生成会话的标识
def generate_session_name():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

#加载所有会话信息
def load_sessions():
    sessions_list = [] #历史会话列表
    #加载sessions的所有信息
    if os.path.exists("sessions"):  #判断文件夹是否存在
       file_list =os.listdir("sessions")  #获取当前目录下的所有文件
       for filename in file_list:
           if filename.endswith(".json"): #判断文件名是否以.json结尾
               sessions_list.append(filename[:-5:]) #获取文件名，去掉.json
    return sessions_list



print("------------------->重新执行此文件，渲染展示页面")

# 设置页面配置项
st.set_page_config(
    page_title="AI智能伴侣",  # 整个网页的标题
    page_icon="🤖",  # 网页标题旁的图标
    layout="wide",  # 控制整个网页的布局
    initial_sidebar_state="expanded",  # 侧边栏的状态
    menu_items={  # 点击选项后往哪个页面跳转

    }
)

# 大标题
st.title("AI智能伴侣")

# logo
st.logo("../Chapter Three/Resources/logo.png")

# 初始化聊天信息(保存聊天信息)
if "messages" not in st.session_state:
    st.session_state.messages = []

#昵称
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小甜甜"

#性格
if "Personality" not in st.session_state:
    st.session_state.Personality = "无"

#会话标识
if "current_session" not in st.session_state:
    #现在的时间  年-月-日_时-分-秒
    st.session_state.current_session = generate_session_name()   #当前会话的名字





# 左侧侧边栏---with：streamlit 中上下文管理器
with st.sidebar:
    # 会话信息
    st.subheader("AI 控制面板")
    # 新建会话按钮
    if st.button("新建会话", width="stretch", icon="👩🏻‍❤️‍💋‍👨🏻"):  # 宽度设置为 stretch 代表铺满整个容器
        # 1 保存当前会话
        save_session()

        # 2 创建新的会话
        if st.session_state.messages:  # 如果 session_state.messages 不为空
            # 保存当前会话
            save_session()
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            st.rerun()  # 重新执行此文件，渲染展示页面

    # 会话历史
    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        col1, col2 = st.columns([4, 1])
        with col1:
            if st.button(session, icon="💌", key=f"load_{session}"):  # 历史会话按钮
                # 加载该会话的 JSON 文件
                with open(f"sessions/{session}.json", "r", encoding="utf-8") as f:
                    session_data = json.load(f)
                # 恢复会话数据到 session_state
                st.session_state.current_session = session_data["current_session"]
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.Personality = session_data["Personality"]
                st.rerun()
        with col2:
            if st.button("", icon="❌️", key=f"delete_{session}"):  # 删除历史会话按钮
                # 删除该会话文件
                os.remove(f"sessions/{session}.json")
                st.rerun()

    st.subheader("💑伴侣信息")  # 添加侧边栏并在侧边栏中添加一个子标题，名称为伴侣的信息
    nick_name = st.text_input("昵称", placeholder="请输入昵称", value=st.session_state.nick_name)  # 在侧边栏中添加一个输入框，名称为昵称
    Personality = st.text_area("性格", placeholder="请输入性格",
                               value=st.session_state.Personality)  # 在侧边栏中添加一个输入框，名称为性格，text_ area 为一个文本域

    # 检测昵称或性格是否发生变化，如果变化则更新并保存会话
    if nick_name != st.session_state.nick_name or Personality != st.session_state.Personality:
        st.session_state.nick_name = nick_name
        st.session_state.Personality = Personality
        save_session()  # 实时保存更改
        st.rerun()  # 重新运行以应用新的系统提示词



# 系统提示词
system_prompt = """
        你叫%s，现在是用户的真实伴侣，请完全代入伴侣角色。：
        规则：
            1. 每次只回1条消息
            2. 禁止任何场景或状态描述性文字
            3. 匹配用户的语言
            4. 回复简短，像微信聊天一样
            5. 有需要的话可以用❤️🌸等emoji表情
            6. 用符合伴侣性格的方式对话
            7. 回复的内容, 要充分体现伴侣的性格特征
        伴侣性格：
            %s
        你必须严格遵守上述规则来回复用户。
    """



# 展示聊天信息
for message in st.session_state.messages:  # {"role": "user", "content": Prompt}
    st.chat_message(message["role"]).write(message["content"])
    # if message["role"] == "user":
    #     st.chat_message("user").write(message["content"])   #如果是用户的话，就展示用户输入的提示词
    # else:
    #     st.chat_message("assistant").write(message["content"]) #如果不是用户的话，就展示AI大模型返回的答案

# 创建与AI大模型交互的客户端对象(DEEPSEEK_API_KEY 环境变量的名字，值为DeepSeek的值)
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")

# chat_input为聊天输入框     chat为聊天
Prompt = st.chat_input("请倾诉")
if Prompt:
    st.chat_message("user").write(Prompt)  # chat_message通常配合chat_input使用，作用为展示用户(user)输入的提示词
    print("----------->调用AI大模型，提示词：", Prompt)  # print是输出在控制台，也就是终端的
    st.session_state.messages.append({"role": "user", "content": Prompt})  # 将用户输入的提示词添加到session_state.messages中

    # 调用AI大模型
    # 与大模型进行交互(参数)
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.Personality)},  # 系统提示
            *st.session_state.messages,  # 用户输入，解包列表，让其拥有会话记忆
        ],
        stream=True)

    # 输出大模型返回的结果(非流式输出的结果)
    # print("<-----------AI大模型返回结果：",response.choices[0].message.content)
    # st.chat_message("assistant").write(response.choices[0].message.content)   #assistant通常配合chat_input使用，作用为展示AI大模型返回的答案

    # 输出大模型返回的结果(流式输出的结果)
    # 流式输出是将输出结果(一个一个的包)遍历给一个变量，再由字符串接收输出出来
    response_message = st.empty()  # 创建一个空的容器，用于存储大模型返回的答案
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)  # 每次循环更新容器，形成流式输出

    # 保存大模型返回的答案
    st.session_state.messages.append({"role": "assistant", "content": full_response})

