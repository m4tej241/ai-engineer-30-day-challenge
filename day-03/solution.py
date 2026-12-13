"""
Day 3 — reference solution. Try exercise.py yourself first.
"""

import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

api_key = os.environ.get("ANTHROPIC_API_KEY")
if not api_key:
    raise SystemExit(
        "ANTHROPIC_API_KEY not set. Make sure .env exists in the project root "
        "with your key from console.anthropic.com/settings/keys"
    )

client = Anthropic(api_key=api_key)
MODEL = "claude-opus-5-5"
MAX_TOKENS = 4000
OUTPUT_CONFIG = {"effort": "low"}


def get_text(response):
    return "".join(block.text for block in response.content if block.type == "text")


def ask_once(text):
    """A single, history-free call: what we did on Days 1 and 2."""
    return client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        output_config=OUTPUT_CONFIG,
        messages=[{"role": "user", "content": text}],
    )


def exercise_1_stateless():
    print("\n--- Exercise 1: the API is stateless ---")
    ask_once("My name is Alex and my favourite colour is green.")
    second = ask_once("What's my name and favourite colour?")
    print(get_text(second))  # it has no idea: the first call is gone


def exercise_2_manual_history():
    print("\n--- Exercise 2: memory by resending history ---")
    messages = [
        {"role": "user", "content": "My name is Alex and my favourite colour is green."},
        # We wrote this "assistant" turn ourselves. The model never said it,
        # but it treats the history as truth.
        {"role": "assistant", "content": "Nice to meet you, Alex! Green is a great colour."},
        {"role": "user", "content": "What's my name and favourite colour?"},
    ]
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        output_config=OUTPUT_CONFIG,
        messages=messages,
    )
    print(get_text(response))


def chat(history, user_text, system=None):
    """Send one user turn with full history. Mutates `history` in place.
    Returns (text, usage)."""
    history.append({"role": "user", "content": user_text})

    kwargs = dict(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        output_config=OUTPUT_CONFIG,
        messages=history,
    )
    if system is not None:
        kwargs["system"] = system

    response = client.messages.create(**kwargs)

    if response.stop_reason == "refusal":
        # Rare, but check before reading content. Drop the user turn so the
        # history stays valid (user/assistant alternating).
        history.pop()
        return "[the model declined to answer]", response.usage

    # Keep the FULL content (thinking + text blocks), not just the text.
    history.append({"role": "assistant", "content": response.content})
    return get_text(response), response.usage


def print_history(history):
    for i, msg in enumerate(history):
        content = msg["content"]
        if isinstance(content, str):
            detail = content[:60] + ("..." if len(content) > 60 else "")
        else:
            detail = [block.type for block in content]
        print(f"  [{i}] {msg['role']:<9} {detail}")


def exercise_3_chat_helper():
    print("\n--- Exercise 3: chat() helper ---")
    history = []
    for text in [
        "I'm learning Python to become an AI engineer.",
        "Suggest one small project for this week.",
        "Remind me: what am I learning and why?",
    ]:
        reply, _ = chat(history, text)
        print(f"\nyou> {text}\nclaude> {reply}")

    print("\nWhat history looks like now:")
    print_history(history)


def exercise_4_system_prompt():
    print("\n--- Exercise 4: system prompt ---")
    system = "You are a grumpy pirate. Keep answers to 2 sentences."
    history = []
    for text in [
        "What's the weather like at sea today?",
        "Can you recommend a good book?",
        "What's 12 times 12?",
    ]:
        reply, _ = chat(history, text, system=system)
        print(f"\nyou> {text}\npirate> {reply}")

    roles = {msg["role"] for msg in history}
    print(f"\n{len(history)} messages in history, roles used: {roles}")
    print("No 'system' role in history: the system prompt is a separate parameter.")


def exercise_5_token_growth():
    print("\n--- Exercise 5: input tokens grow every turn ---")
    questions = [
        "Give me a one-line definition of an embedding.",
        "How is that different from a token?",
        "Why do vector databases store embeddings?",
        "Name one popular vector database.",
        "Summarise everything we discussed in one sentence.",
    ]
    history = []
    total_input = 0
    first_turn_input = None
    for i, q in enumerate(questions, start=1):
        _, usage = chat(history, q)
        total_input += usage.input_tokens
        if first_turn_input is None:
            first_turn_input = usage.input_tokens
        print(f"turn {i}: input={usage.input_tokens:>5}  output={usage.output_tokens:>5}")

    print(f"\ntotal input tokens over the conversation: {total_input}")
    print(f"rough one-shot equivalent (5 x turn-1 size): {5 * first_turn_input}")
    print("The difference is the price of memory: every turn re-sends all earlier turns.")


if __name__ == "__main__":
    exercise_1_stateless()
    exercise_2_manual_history()
    exercise_3_chat_helper()
    exercise_4_system_prompt()
    exercise_5_token_growth()
