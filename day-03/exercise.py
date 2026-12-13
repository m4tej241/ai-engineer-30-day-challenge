"""
Day 3 — Multi-turn chat (conversation state).

Work through the TODOs in order. Run this file after each one:
    python exercise.py

See day-03/README.md for the concepts and exercise descriptions.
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
# Chat doesn't need deep reasoning; low effort = faster + cheaper.
OUTPUT_CONFIG = {"effort": "low"}


def get_text(response):
    """Pull the text out of a response. Block 0 may be a 'thinking' block,
    so don't rely on response.content[0].text."""
    return "".join(block.text for block in response.content if block.type == "text")


def exercise_1_stateless():
    """TODO 1: Two separate calls. Show the second one has no memory of the first."""
    print("\n--- Exercise 1: the API is stateless ---")
    intro = "My name is Alex and my favourite colour is green."
    question = "What's my name and favourite colour?"
    # TODO: call client.messages.create(...) with messages=[{"role": "user", "content": intro}]
    #   (pass model=MODEL, max_tokens=MAX_TOKENS, output_config=OUTPUT_CONFIG)
    # TODO: make a SECOND, separate call with a fresh messages list containing only `question`.
    #   Print get_text(...) of the second response.


def exercise_2_manual_history():
    """TODO 2: One call with the whole conversation in the messages list."""
    print("\n--- Exercise 2: memory by resending history ---")
    # TODO: build a messages list with 3 entries:
    #   user:      "My name is Alex and my favourite colour is green."
    #   assistant: a reply you write yourself, e.g. "Nice to meet you, Alex!"
    #   user:      "What's my name and favourite colour?"
    # Send it in ONE call and print the answer.


def chat(history, user_text, system=None):
    """TODO 3: Append the user turn, call the API, append the assistant turn, return the text.

    For exercise 5, return (text, response.usage) instead of just text,
    and update the callers in exercises 3 and 4.
    """
    # TODO: history.append({"role": "user", "content": user_text})
    # TODO: build kwargs for client.messages.create; only pass `system=` if it's not None
    # TODO: history.append({"role": "assistant", "content": response.content})
    #   ^ the whole content list, thinking blocks included, not just the text!
    # TODO: return get_text(response)
    pass


def exercise_3_chat_helper():
    """TODO 3 (continued): Use chat() for a 3-turn conversation, then inspect history."""
    print("\n--- Exercise 3: chat() helper ---")
    history = []
    # TODO: call chat(history, ...) three times, e.g.
    #   "I'm learning Python to become an AI engineer."
    #   "Suggest one small project for this week."
    #   "Remind me: what am I learning and why?"
    # Print each reply.
    #
    # TODO: then loop over history and print each message's role, plus:
    #   - if content is a str, print it (shortened)
    #   - otherwise print the block types, e.g. [b.type for b in content]


def exercise_4_system_prompt():
    """TODO 4: Persona via system prompt, held across turns."""
    print("\n--- Exercise 4: system prompt ---")
    system = "You are a grumpy pirate. Keep answers to 2 sentences."
    history = []
    # TODO: 3 turns with chat(history, ..., system=system). Does the pirate survive to turn 3?
    # TODO: print len(history) and confirm no message in it has role "system".


def exercise_5_token_growth():
    """TODO 5: Watch input tokens climb as history grows."""
    print("\n--- Exercise 5: input tokens grow every turn ---")
    questions = [
        "Give me a one-line definition of an embedding.",
        "How is that different from a token?",
        "Why do vector databases store embeddings?",
        "Name one popular vector database.",
        "Summarise everything we discussed in one sentence.",
    ]
    history = []
    # TODO: loop over questions with chat() (returning usage), print per turn:
    #   f"turn {i}: input={usage.input_tokens} output={usage.output_tokens}"
    # TODO: track and print the total input tokens across all 5 turns.


if __name__ == "__main__":
    exercise_1_stateless()
    exercise_2_manual_history()
    exercise_3_chat_helper()
    exercise_4_system_prompt()
    exercise_5_token_growth()
