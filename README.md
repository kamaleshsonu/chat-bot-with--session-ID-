
# Chatbot with Session-Based Conversation History

## 1. Project Overview

This project demonstrates how to build a **conversational chatbot using LangChain, Ollama, and Gemma 2B**.

The main purpose of this project is to understand how a chatbot can maintain **separate conversation histories for different users or sessions**.

For example:

* `chat1` → Kamlesh's conversation
* `chat2` → John's conversation

Both users can use the same LLM, but their conversation histories remain separate.

---

## 2. Technologies Used

* Python
* LangChain
* LangChain Core
* LangChain Community
* LangChain Ollama
* Ollama
* Gemma 2B
* RunnableWithMessageHistory
* ChatPromptTemplate
* ChatMessageHistory

---

## 3. Project Architecture

```text
                    User
                     |
                     v
        RunnableWithMessageHistory
                     |
                     v
             Session ID
             /         \
            /           \
       chat1             chat2
        |                 |
        v                 v
    Kamlesh              John
    History              History
        \                 /
         \               /
          v             v
              Prompt
                |
                v
            ChatOllama
                |
                v
             Ollama
                |
                v
             Gemma 2B
```

---

## 4. Why Session ID Is Required

The `session_id` identifies a particular conversation.

For example:

```python
config_kamlesh = {
    "configurable": {
        "session_id": "chat1"
    }
}
```

This creates a conversation for Kamlesh.

For John:

```python
config_john = {
    "configurable": {
        "session_id": "chat2"
    }
}
```

Now `chat1` and `chat2` have independent histories.

---

## 5. Example

### Kamlesh

First message:

```text
Hi, my name is Kamlesh and I am learning Generative AI.
```

Later:

```text
What is my name?
```

The chatbot can answer:

```text
Your name is Kamlesh.
```

---

### John

First message:

```text
Hi, my name is John and I am learning Python.
```

Later:

```text
What is my name?
```

The chatbot can answer:

```text
Your name is John.
```

The important point is that John's conversation does not contain Kamlesh's history.

---

# 6. Project Structure

```text
chatbot-withsessionID/
│
├── app.py
├── requirements.txt
├── pyproject.toml
├── uv.lock
└── README.md
```

---

# 7. Requirements

The project requires:

```text
ipykernel
langchain
langchain-core
langchain-community
langchain-ollama
```

Install them using:

```bash
pip install -r requirements.txt
```

If using `uv`:

```bash
uv add -r requirements.txt
```

---

# 8. Install Ollama

Install Ollama on your machine.

Then download the Gemma 2B model:

```bash
ollama pull gemma:2b
```

Verify the model:

```bash
ollama list
```

You should see:

```text
gemma:2b
```

You can also test the model:

```bash
ollama run gemma:2b
```

---

# 9. Creating the LLM

The project uses `ChatOllama`:

```python
from langchain_ollama import ChatOllama

model = ChatOllama(
    model="gemma:2b",
    temperature=0
)
```

Here:

* `ChatOllama` connects LangChain to Ollama.
* `gemma:2b` is the local LLM.
* `temperature=0` makes the responses more deterministic.

---

# 10. Creating the Prompt

The project uses `ChatPromptTemplate`:

```python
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
```

The `MessagesPlaceholder` is important.

It provides a location where the conversation history can be inserted.

Conceptually:

```text
System Message
      +
Conversation History
      +
New User Message
      ↓
      LLM
```

---

# 11. Creating the Chain

```python
chain = prompt | model
```

This creates a simple LangChain pipeline:

```text
Prompt
  ↓
LLM
  ↓
Response
```

---

# 12. Conversation Storage

The project creates a Python dictionary:

```python
store = {}
```

This dictionary stores conversation histories based on the session ID.

For example:

```text
store
│
├── chat1 → Kamlesh conversation
│
└── chat2 → John conversation
```

---

# 13. Creating Session History

```python
def get_session_history(session_id: str) -> BaseChatMessageHistory:

    if session_id not in store:
        store[session_id] = ChatMessageHistory()

    return store[session_id]
```

This function checks whether a session already exists.

If it doesn't exist:

```python
store[session_id] = ChatMessageHistory()
```

creates a new conversation history.

If it already exists, the existing history is returned.

---

# 14. RunnableWithMessageHistory

```python
with_message_history = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="messages"
)
```

This connects the chain with conversation history.

It allows LangChain to:

1. Identify the session.
2. Retrieve its previous messages.
3. Add the new message.
4. Send the complete conversation to the LLM.
5. Store the response.

---

# 15. Creating a Session for Kamlesh

```python
config_kamlesh = {
    "configurable": {
        "session_id": "chat1"
    }
}
```

Now all requests using:

```text
chat1
```

belong to Kamlesh's conversation.

---

# 16. Creating a Session for John

```python
config_john = {
    "configurable": {
        "session_id": "chat2"
    }
}
```

All requests using:

```text
chat2
```

belong to John's conversation.

---

# 17. Complete Example

```python
from langchain_ollama import ChatOllama

from langchain_core.messages import HumanMessage
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from langchain_community.chat_message_histories import ChatMessageHistory


# Create LLM
model = ChatOllama(
    model="gemma:2b",
    temperature=0
)


# Create Prompt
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


# Create Chain
chain = prompt | model


# Conversation Storage
store = {}


def get_session_history(session_id: str) -> BaseChatMessageHistory:

    if session_id not in store:
        store[session_id] = ChatMessageHistory()

    return store[session_id]


# Add Message History
with_message_history = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="messages"
)


# ============================================
# Kamlesh - chat1
# ============================================

config_kamlesh = {
    "configurable": {
        "session_id": "chat1"
    }
}


response = with_message_history.invoke(
    {
        "messages": [
            HumanMessage(
                content="Hi, my name is Kamlesh and I am learning Generative AI."
            )
        ],
        "language": "English"
    },
    config=config_kamlesh
)

print("Kamlesh:", response.content)


response = with_message_history.invoke(
    {
        "messages": [
            HumanMessage(
                content="What is my name?"
            )
        ],
        "language": "English"
    },
    config=config_kamlesh
)

print("Kamlesh:", response.content)


# ============================================
# John - chat2
# ============================================

config_john = {
    "configurable": {
        "session_id": "chat2"
    }
}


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

print("John:", response.content)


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

print("John:", response.content)
```

---

# 18. Important Concept

The LLM itself does **not automatically remember users**.

The application maintains the conversation history.

```text
                  LLM
                   |
                   | No permanent memory
                   |
                   v
          Application Memory
                   |
          ┌────────┴────────┐
          ↓                 ↓
       chat1              chat2
       Kamlesh              John
```

The `session_id` tells the application which conversation history should be provided to the LLM.

---

# 19. In-Memory Storage Limitation

Currently:

```python
store = {}
```

stores everything in Python memory.

Therefore:

```text
Start application
       ↓
Conversation created
       ↓
store contains history
       ↓
Stop application
       ↓
store disappears
       ↓
Conversation history is lost
```

This is suitable for **learning and experimentation**, but not for production.

For production applications, conversation history can be stored in databases or persistent stores such as:

* Redis
* PostgreSQL
* SQLite
* Other supported persistence systems

---

# 20. Current Deprecation Warning

You may see:

```text
RunnableWithMessageHistory is deprecated.
Use LangGraph's built-in persistence instead.
```

You may also see a warning related to:

```python
langchain_community.chat_message_histories
```

These are warnings rather than runtime errors.

The application can still run, but newer LangChain/LangGraph applications should increasingly use **LangGraph persistence/checkpointing**.

---

# 21. Learning Purpose

This project is mainly designed to teach the following concepts:

```text
1. ChatOllama
2. Local LLM
3. Prompt Templates
4. Message History
5. Session IDs
6. Multiple Conversations
7. RunnableWithMessageHistory
8. Chain composition
9. Conversation state
```

---

# 22. Next Step

The natural next version of this project is to rebuild the same application using **LangGraph**.

Instead of:

```text
RunnableWithMessageHistory
        ↓
ChatMessageHistory
        ↓
session_id
```

we can use:

```text
LangGraph
    ↓
State
    ↓
Messages
    ↓
Checkpointer
    ↓
thread_id
```

This is the more important architecture to learn if the goal is to move toward **Agentic AI and production LangGraph applications**.
