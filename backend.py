import os
from groq import Groq
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_response(prompt, temperature=0.7, max_tokens=300, stream=True):
    """
    Generate a response using Groq (LLaMA3 or other supported models).
    If stream=True, yields chunks of text.
    """
    response = client.chat.completions.create(
        model=os.getenv("MODEL", "llama3-70b-8192"),
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        max_tokens=max_tokens,
        stream=stream
    )

    if stream:
        for chunk in response:
            if hasattr(chunk.choices[0].delta, "content") and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    else:
        yield response.choices[0].message.content.strip()
