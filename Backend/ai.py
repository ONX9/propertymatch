import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def interpret_property_request(message: str) -> str:
    response = client.responses.create(
        model="gpt-5-mini",
        instructions=(
            "You are a real estate search assistant. "
            "Extract property search requirements from the user's message. "
            "Return ONLY valid JSON with exactly these fields: "
            "location, bedrooms, max_price. "
            "Use null when the user has not provided a value. "
            "Convert prices expressed in millions into whole numbers. "
            "For example, 45 million becomes 45000000."
        ),
        input=message,
    )

    return response.output_text