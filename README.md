# LCEL Buffer Memory Demo

This project demonstrates a simple LangChain Expression Language pipeline using the `|` operator:

```python
chain = prompt | model | output_parser
```

The prompt uses two variables: `{topic}` and `{level}`. The backend invokes the chain by passing both values and stores the full conversation using `InMemoryChatMessageHistory`.

## Project Structure

```text
lcel_buffer_memory_app/
├── backend/
│   ├── __init__.py
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   └── src/
│       ├── main.jsx
│       └── style.css
├── requirements.txt
├── .env.example
└── README.md
```

## Backend Setup

At the project root:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```bash
cp .env.example .env
```

Add your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

Run the backend:

```bash
uvicorn backend.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

## Frontend Setup

At the project root/frontend:

```bash
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## API Endpoints

### Invoke Chain

```http
POST /invoke
```

Request body:

```json
{
  "topic": "linear regression",
  "level": "beginner"
}
```

Response:

```json
{
  "answer": "...",
  "chat_history": "..."
}
```

### View Memory

```http
GET /memory
```

### Clear Memory

```http
DELETE /memory
```

## Important Code

```python
prompt = ChatPromptTemplate.from_template(
    """
You are a helpful tutor.

Previous conversation:
{chat_history}

Create a short explanation about {topic} for a {level} learner.
Keep it clear and practical.
"""
)

model = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0.3)
output_parser = StrOutputParser()

chain = prompt | model | output_parser
```

The memory is updated after every chain call:

```python
from langchain_core.chat_history import InMemoryChatMessageHistory

memory = InMemoryChatMessageHistory()
memory.add_user_message(user_input)
memory.add_ai_message(answer)
```
