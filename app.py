import streamlit as st
import uuid
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage


st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖",
    layout="wide"
)


# Initialize session state
if "chats" not in st.session_state:
    chat_id = str(uuid.uuid4())

    st.session_state.chats = {
        chat_id: {
            "title": "New Chat",
            "messages": []
        }
    }

    st.session_state.active_chat = chat_id


# Sidebar
with st.sidebar:

    st.title("🤖 My AI Chatbot")

    # New Chat button
    if st.button("＋ New Chat", use_container_width=True):

        chat_id = str(uuid.uuid4())

        st.session_state.chats[chat_id] = {
            "title": "New Chat",
            "messages": []
        }

        st.session_state.active_chat = chat_id

        st.rerun()

    st.divider()

    st.subheader("Recent History")

    # Display previous chats
    for chat_id, chat in reversed(
        list(st.session_state.chats.items())
    ):

        if st.button(
            chat["title"],
            key=chat_id,
            use_container_width=True
        ):

            st.session_state.active_chat = chat_id

            st.rerun()


# Get active conversation
active_chat = st.session_state.active_chat

chat_data = st.session_state.chats[active_chat]


# Main page
st.title("How can I help you today?")

# Display conversation history
for message in chat_data["messages"]:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# User input
user_input = st.chat_input("Ask me anything...")


if user_input:

    # Save user message
    chat_data["messages"].append({
        "role": "user",
        "content": user_input
    })

    # Set chat title from first question
    if chat_data["title"] == "New Chat":

        chat_data["title"] = user_input[:30]

    # Display user message
    with st.chat_message("user"):
        st.write(user_input)

    # Generate response
    with st.chat_message("assistant"):

        config = {
            "configurable": {
                "thread_id": active_chat
            }
        }

        response = chatbot.invoke(
            {
                "messages": [
                    HumanMessage(content=user_input)
                ]
            },
            config=config
        )

        answer = response["messages"][-1].content

        # Extract text only
        if isinstance(answer, list):

            answer = "".join(
                block["text"]
                for block in answer
                if isinstance(block, dict)
                and block.get("type") == "text"
            )

        st.write(answer)

    # Save assistant response
    chat_data["messages"].append({
        "role": "assistant",
        "content": answer
    })