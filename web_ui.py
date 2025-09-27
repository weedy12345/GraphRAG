import streamlit as st
from streamlit_float import *
import api
from web_ui_func import *

# Initialize session state
session_init()
# Set page title, icon, and layout
st.set_page_config(page_title="GraphRAG", layout="wide")
# st.logo(image='./image/logo.png', icon_image='./image/logo.png')

#### Left Settings Panel ####
left_settings = st.sidebar
left_settings.image('./image/logo.png')

# Query limit slider
# Arguments: title, min_value, max_value, default_value, step
limit = left_settings.slider("Cypher Limit", 0, 20, 10, 1)
if limit != st.session_state.limit:
    st.session_state.limit = limit
    api.change_limit(limit)

# Divider
left_settings.divider()

# Model selection
model_name = left_settings.selectbox(
    '模型选择',
    ('gpt-4o', 'gpt-4', 'gpt-3.5-turbo', 'qwen', 'glm-4')
)
# Change model if the selection is different from the previous one
if model_name != st.session_state.model_name:
    st.session_state.model_name = model_name
    api.change_model(model=model_name)

left_settings.divider()

# History window size
history_window = left_settings.number_input("历史对话轮次", 0, 10, 5, 1)
if history_window != st.session_state.history_window:
    st.session_state.history_window = history_window
    clear_chat()

# Image-related settings
left_settings.divider()
st.session_state.image = left_settings.file_uploader("上传图片", type=["png", "jpg", "jpeg", "webp"])
if st.session_state.image is not None:
    left_settings.image(st.session_state.image)
imgModelName = left_settings.selectbox(
    "图片输入处理模型",
    ("tongyi", "gpt", "zhipu")
)
if imgModelName != st.session_state.imgModelName:
    st.session_state.imgModelName = imgModelName

# Button to clear chat history
left_settings.button("清空对话记录", on_click=clear_chat)

#### Chat Area ####

# Initialize chat history if it doesn't exist
if "messages" not in st.session_state.keys():
    st.session_state.messages = [
        # The welcome message emoji has been changed to a red flag
        {"role": "assistant", "content": "欢迎来到GraphRAG, 在底部输入你的问题吧！🐱"}
    ]

# User input box
user_input()

st.session_state.query = "中国的首都是？"
# Append user query to messages
if st.session_state.query != "":
    st.session_state.messages.append({"role": "user", "content": st.session_state.query})
    st.session_state.query = ""

# Display chat messages
for message in st.session_state.messages:
    if message["role"] == "Image":
        with st.chat_message("Image", avatar=":material/photo_library:"):
            st.image(message["content"])
    elif message["role"] == "user":
        # Using the special name "user" in st.chat_message aligns the message to the right.
        with st.chat_message("user", avatar=":material/face:"):
            st.write(message["content"])
    elif message["role"] == "assistant":
        # Any other name (like "assistant") aligns the message to the left.
        with st.chat_message("assistant", avatar=":material/smart_toy:"):
            st.write(message["content"])
    scroll_down()

# Generate and display assistant's response if the last message is not from the assistant
if st.session_state.messages[-1]["role"] != "assistant":
    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        with st.spinner("Thinking..."):
            # st.session_state.messages[-1]["content"] = '中国的首都是？'           
            query = st.session_state.messages[-1]["content"]
            # If the query includes an image
            if len(st.session_state.messages) > 1 and st.session_state.messages[-2]["role"] == "Image":
                full_response = api.analyze_image(st.session_state.messages[-2]["content"], query, st.session_state.imgModelName)
                st.write(full_response)
            else:
                response = api.chat_stream(query)  # Get the response
                full_response = st.write_stream(response)  # Display the response
            scroll_down()
            api.save_history(query, full_response)
            # Add the assistant's response to the chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})

# Get the current theme base as requested by the user
current_theme = st.get_option('theme.base')