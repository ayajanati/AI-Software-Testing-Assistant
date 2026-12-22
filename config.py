import os
import json

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()


def get_llm():
    api_key = os.getenv("GOOGLE_API_KEY")
    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing from your .env file."
        )

    return ChatGoogleGenerativeAI(
        model=model_name,
        temperature=0.2,
        timeout=120,
        max_retries=2
    )


def generate_structured(llm, schema, instructions, data):
    structured_llm = llm.with_structured_output(
        schema,
        method="json_schema"
    )

    messages = [
        SystemMessage(content=instructions),
        HumanMessage(
            content=json.dumps(data, ensure_ascii=False)
        )
    ]

    result = structured_llm.invoke(messages)

    return schema.model_validate(result)