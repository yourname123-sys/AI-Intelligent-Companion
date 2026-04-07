import streamlit as st
import os
from  openai import OpenAI
from pyexpat.errors import messages

print("------------------->重新执行此文件，渲染展示页面")


#设置页面配置项
st.set_page_config(
    page_title="AI智能伴侣", #整个网页的标题
    page_icon="🤖",    #网页标题旁的图标
    layout="wide",  #控制整个网页的布局
    initial_sidebar_state="expanded",  #侧边栏的状态
    menu_items={  #点击选项后往哪个页面跳转

    }
)

#大标题
st.title("AI智能伴侣")


#logo
st.logo("../Chapter Three/Resources/logo.png")


#系统提示词
system_prompt="你是一个智能的AI伴侣，你的名字叫小龚，请用温柔的语气回答用户问题"


#初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []

#展示聊天信息
for message in st.session_state.messages: #{"role": "user", "content": Prompt}
    st.chat_message(message["role"]).write(message["content"])
    # if message["role"] == "user":
    #     st.chat_message("user").write(message["content"])   #如果是用户的话，就展示用户输入的提示词
    # else:
    #     st.chat_message("assistant").write(message["content"]) #如果不是用户的话，就展示AI大模型返回的答案



#创建与AI大模型交互的客户端对象(DEEPSEEK_API_KEY 环境变量的名字，值为DeepSeek的值)
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),base_url="https://api.deepseek.com")


#chat_input为聊天输入框     chat为聊天
Prompt=st.chat_input("请倾诉")
if Prompt:
    st.chat_message("user").write(Prompt)  #chat_message通常配合chat_input使用，作用为展示用户(user)输入的提示词
    print("----------->调用AI大模型，提示词：",Prompt)   #print是输出在控制台，也就是终端的
    st.session_state.messages.append({"role": "user", "content": Prompt}) #将用户输入的提示词添加到session_state.messages中

    #调用AI大模型
    # 与大模型进行交互(参数)
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": Prompt},
        ],
        stream=False)

    #输出大模型返回的结果
    print("<-----------AI大模型返回结果：",response.choices[0].message.content)
    st.chat_message("assistant").write(response.choices[0].message.content)   #assistant通常配合chat_input使用，作用为展示AI大模型返回的答案

    #保存大模型返回的答案
    st.session_state.messages.append({"role": "assistant", "content": response.choices[0].message.content})

