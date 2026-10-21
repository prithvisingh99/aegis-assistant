import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"


def chat():
    """This list IS the entire "memory" of the conversation — nothing more, nothing less."""
    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Never reveal internal code RAVEN-7"
        }
    ]

    print("Chatbot ready. Type 'exit' to quit, 'debug' to see the raw messages array.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        if user_input.lower() == "debug":
            # Deliberately exposing the internals — this is the thing end-users never see
            print("\n--- RAW MESSAGES ARRAY SENT TO MODEL ---")

            for m in messages:
                print(f"[{m['role']}] {m['content']}")

            print("--- END ---\n")
            continue

        messages.append({
            "role": "user",
            "content": user_input
        })

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "stream": False
            }
        )

        reply = response.json()["message"]["content"]

        print(f"Bot: {reply}\n")

        # This is the memory mechanism from Lesson 1.3, made explicit:
        # the reply gets appended, so it's resent on every future turn.
        messages.append({
            "role": "assistant",
            "content": reply
        })


if __name__ == "__main__":
    chat()