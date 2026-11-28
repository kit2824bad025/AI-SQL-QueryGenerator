import os
import time

from dotenv import load_dotenv
from google import genai

from backend.prompt import build_sql_prompt


# Load environment variables
load_dotenv()

# Read API key 
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing in .env")


# Create Gemini client
client = genai.Client(api_key=api_key)


# Gemini model
MODEL_NAME = "gemini-4-hydrogen"
# Maximum retry attempts
MAX_RETRIES = 2


def generate_sql(user_question):

    # Build prompt
    prompt = build_sql_prompt(user_question)

    for attempt in range(MAX_RETRIES + 1):

        try:

            # Send prompt to Gemini
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            # Get generated response safely
            generated_text = (response.text or "").strip()

            # Check empty response
            if not generated_text:

                raise Exception(
                    "Gemini returned an empty response."
                )

            # Reject unsupported or dangerous requests
            if generated_text.upper() == "INVALID_REQUEST":

                raise Exception(
                    "This question is not supported. "
                    "Only safe SELECT queries are allowed."
                )

            # Return generated SQL
            return generated_text

        except Exception as error:

            error_message = str(error)

            print(
                f"Gemini API attempt "
                f"{attempt + 1}/{MAX_RETRIES + 1} failed: "
                f"{error_message}"
            )

            # Quota or rate limit error
            if (
                "429" in error_message
                or "RESOURCE_EXHAUSTED" in error_message
            ):

                raise Exception(
                    "Gemini API quota or rate limit exceeded. "
                    "Please try again later or check your API usage."
                )

            # Temporary server error
            if (
                "503" in error_message
                or "UNAVAILABLE" in error_message
                or "500" in error_message
                or "INTERNAL" in error_message
            ):

                if attempt < MAX_RETRIES:

                    time.sleep(2)

                    continue

                raise Exception(
                    "Gemini API is temporarily unavailable. "
                    "Please try again later."
                )
            # Other errors
            raise Exception(
                f"Gemini API error: {error_message}"
            )

    raise Exception(
        "Unable to generate SQL after multiple attempts."
    )


# Test the function directly
if __name__ == "__main__":

    question = (
        "Show all students who scored more than 80 in Python."
    )

    try:

        sql_query = generate_sql(question)

        print("\nGenerated SQL:")
        print(sql_query)

    except Exception as error:

        print("\nError:")
        print(error)