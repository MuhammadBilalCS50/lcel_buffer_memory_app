import os
from typing import Dict, List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(title="LCEL Buffer Memory Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Buffer memory keeps the complete conversation in memory while the backend process is running.
memory = InMemoryChatMessageHistory()


def format_chat_history() -> str:
    """Convert stored chat messages into a readable buffer string for the prompt/API."""
    lines = []
    for message in memory.messages:
        role = "Human" if message.type == "human" else "AI"
        lines.append(f"{role}: {message.content}")
    return "\n".join(lines)

prompt = ChatPromptTemplate.from_template(
    """
You are a helpful tutor.

Previous conversation:
{chat_history}

Create a short explanation about {topic} for a {level} learner.
Keep it clear and practical.
"""
)

model = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    temperature=0.3,
)

output_parser = StrOutputParser()

# LCEL pipeline using | operator:
# prompt -> model -> output parser
chain = prompt | model | output_parser


class ChainRequest(BaseModel):
    topic: str = Field(..., examples=["linear regression"])
    level: str = Field(..., examples=["beginner"])


class ChainResponse(BaseModel):
    answer: str
    chat_history: str


@app.get("/")
def root() -> Dict[str, str]:
    return {"message": "LCEL Buffer Memory API is running"}


@app.post("/invoke", response_model=ChainResponse)
def invoke_chain(request: ChainRequest) -> ChainResponse:
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY is missing. Add it to your .env file.",
        )

    chat_history = format_chat_history()

    user_input = f"Topic: {request.topic}\nLevel: {request.level}"

    answer = chain.invoke(
        {
            "topic": request.topic,
            "level": request.level,
            "chat_history": chat_history,
        }
    )

    memory.add_user_message(user_input)
    memory.add_ai_message(answer)

    updated_history = format_chat_history()
    return ChainResponse(answer=answer, chat_history=updated_history)


@app.get("/memory")
def get_memory() -> Dict[str, str]:
    return {"chat_history": format_chat_history()}


@app.delete("/memory")
def clear_memory() -> Dict[str, str]:
    memory.clear()
    return {"message": "Memory cleared"}
