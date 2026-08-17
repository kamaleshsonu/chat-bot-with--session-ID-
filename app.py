# ============================================
# 1. Imports
# ============================================

from langchain_ollama import ChatOllama

from langchain_core.messages import HumanMessage
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from langchain_community.chat_message_histories import ChatMessageHistory


# ============================================
# 2. Create LLM
# ============================================

model = ChatOllama(
    model="gemma:2b",
    temperature=0
)


# ============================================
# 3. Create Prompt
# ============================================

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful assistant. "
            "Answer all questions to the best of your ability in {language}."
        ),

        MessagesPlaceholder(variable_name="messages"),
    ]
)


# ============================================
# 4. Create Chain
# ============================================

chain = prompt | model


# ============================================
# 5. Create Conversation Storage
# ============================================

store = {}


def get_session_history(session_id: str) -> BaseChatMessageHistory:

    if session_id not in store:
        store[session_id] = ChatMessageHistory()

    return store[session_id]


# ============================================
# 6. Add Message History to Chain
# ============================================

with_message_history = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="messages"
)


# ============================================
# 7. Create Session
# ============================================

config = {
    "configurable": {
        "session_id": "chat1"
    }
}


# ============================================
# 8. First User Message
# ============================================

response = with_message_history.invoke(
    {
        "messages": [
            HumanMessage(
                content="Hi, my name is Kamlesh and I am learning Generative AI."
            )
        ],
        "language": "English"
    },
    config=config
)

print(response.content)


# ============================================
# 9. Second User Message
# ============================================

response = with_message_history.invoke(
    {
        "messages": [
            HumanMessage(
                content="What is my name?"
            )
        ],
        "language": "English"
    },
    config=config
)

print(response.content)


# ============================================
# 10. Second Chat - John
# ============================================

config_john = {
    "configurable": {
        "session_id": "chat2"
    }
}


# First message from John
response = with_message_history.invoke(
    {
        "messages": [
            HumanMessage(
                content="Hi, my name is John and I am learning Python."
            )
        ],
        "language": "English"
    },
    config=config_john
)

print(response.content)


# Second message from John
response = with_message_history.invoke(
    {
        "messages": [
            HumanMessage(
                content="What is my name?"
            )
        ],
        "language": "English"
    },
    config=config_john
)

print(response.content)


