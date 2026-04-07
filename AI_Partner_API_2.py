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
system_prompt="你是一个智能的AI伴侣，你的名字叫小龚，请用温柔可爱的语气回答用户问题"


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
            {"role": "system", "content": system_prompt},  #系统提示
            *st.session_state.messages,   #用户输入，解包列表，让其拥有会话记忆
        ],
        stream=True)
    
    #输出大模型返回的结果(非流式输出的结果)
    # print("<-----------AI大模型返回结果：",response.choices[0].message.content)
    # st.chat_message("assistant").write(response.choices[0].message.content)   #assistant通常配合chat_input使用，作用为展示AI大模型返回的答案


    #输出大模型返回的结果(流式输出的结果)
    #流式输出是将输出结果(一个一个的包)遍历给一个变量，再由字符串接收输出出来
    response_message=st.empty() #创建一个空的容器，用于存储大模型返回的答案
    full_response=""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content=chunk.choices[0].delta.content
            full_response+=content
            response_message.chat_message("assistant").write(full_response)  #每次循环更新容器，形成流式输出


    #保存大模型返回的答案
    st.session_state.messages.append({"role": "assistant", "content": full_response})

