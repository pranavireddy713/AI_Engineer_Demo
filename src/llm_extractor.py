import os
import json
import time
import random

from dotenv import load_dotenv
from google import genai
from groq import Groq
from openai import OpenAI


load_dotenv()


gemini_client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

groq_client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)



def build_prompt(text):

    return f"""
Extract ONLY information explicitly present
in the text.

Do NOT guess.
Do NOT invent missing information.

Return ONLY valid JSON:

{{
    "entity_name": "",
    "description": "",
    "employee_count": "",
    "pricing_model": ""
}}

If information is missing, use an empty string.

TEXT:

{text}
"""

def gemini_extract(text):

    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=build_prompt(text),
        config={
            "response_mime_type": "application/json"
        }
    )

    return json.loads(response.text)


def groq_extract(text):

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": build_prompt(text)
            }
        ],
        response_format={
            "type": "json_object"
        }
    )

    return json.loads(
        response.choices[0].message.content
    )
def deepseek_extract(text):
    return groq_extract(text)



def extract_with_fallback(text):

    models = [
        ("Gemini", gemini_extract),
        ("Groq", groq_extract),
        ("DeepSeek", deepseek_extract)
    ]

    for name, function in models:

        try:

            print(
                f"Trying {name}..."
            )

            result = function(text)

            print(
                f"✓ {name} succeeded"
            )

            return result

        except Exception as error:

            print(
                f"✗ {name} failed:",
                error
            )

            continue

    print(
        "All LLM providers failed."
    )

    return None


if __name__ == "__main__":

    sample_text = """
    Example AI is an artificial intelligence
    company with 50 employees.
    Its product has a freemium pricing model.
    """

    result = extract_with_fallback(
        sample_text
    )

    print()
    print("FINAL RESULT:")
    print(result)