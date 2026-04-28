import os

from dotenv import load_dotenv
from openai import APIConnectionError, AuthenticationError, OpenAI


def main() -> None:
    load_dotenv(override=True)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    base_url = os.getenv("OPENAI_BASE_URL")

    if not api_key:
        raise SystemExit(
            "Missing OPENAI_API_KEY. Set it in your shell or create a .env file."
        )

    client_kwargs = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url

    client = OpenAI(**client_kwargs)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "你是一个简洁的大模型学习助手。",
                },
                {
                    "role": "user",
                    "content": "用三句话解释什么是大模型 API。",
                },
            ],
            temperature=0.2,
        )
    except AuthenticationError as exc:
        raise SystemExit(
            "Authentication failed. Check whether OPENAI_API_KEY is valid, "
            "enabled, and allowed to access the selected model. "
            "This script prefers values from the local .env file."
        ) from exc
    except APIConnectionError as exc:
        raise SystemExit(
            "Connection failed. Check OPENAI_BASE_URL and your network access."
        ) from exc

    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
