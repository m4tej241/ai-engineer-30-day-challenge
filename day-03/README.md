# Day 3 — Multi-turn chat (conversation state)

**Time budget:** ~1.5 hours
**Prereqs:** Day 1 and Day 2 done, venv active, `ANTHROPIC_API_KEY` in the project-root `.env`

## Why this matters

So far every call has been a one-shot: one question, one answer, gone. But every chat product you've used remembers what you said three messages ago. Here's the surprise: **the model doesn't remember anything.** The Messages API is *stateless*. Each request is completely independent. The "memory" is an illusion your code creates by sending the **entire conversation so far** with every new request.

Once that clicks, a lot of AI engineering makes sense: why long chats get slower and more expensive, why context windows matter, why "the bot forgot what I said earlier" happens, and why RAG (Week 2) works at all, since it's just more stuff stuffed into the same `messages` list.

**Analogy:** a stateless REST API with no session. If you want the server to "remember" a shopping cart, the client has to send the whole cart with every request. In Power Automate terms: the model is a flow with no variables that survive between runs, so you pass the entire conversation in as the trigger input every time.

## Core concept: the `messages` list *is* the memory

```python
history = [
    {"role": "user", "content": "My name is Alex."},
    {"role": "assistant", "content": "Nice to meet you, Alex!"},
    {"role": "user", "content": "What's my name?"},
]
response = client.messages.create(model=MODEL, max_tokens=4000, messages=history)
```

The rules:

- Roles are `"user"` and `"assistant"`. The list must **start with a `user` message**, and user and assistant turns take turns.
- The **system prompt is not a message.** It's a separate `system=` parameter that applies to the whole conversation ("You are a pirate", "Answer in Slovak", "You are a support bot for X"). You send it on every request too.
- After each reply, **append the assistant's response to `history`** before the next user message. Forget that step and the model "forgets" its own answers.

### Append `response.content`, not just the text

Today's model (`claude-opus-5-5`) always thinks before answering. So `response.content` is a **list of blocks**: usually a `thinking` block first, then a `text` block. Two consequences:

1. `response.content[0].text` (what you may have used on Day 1) can break, because block 0 might be thinking. Pull the text out by type instead:
   ```python
   text = "".join(b.text for b in response.content if b.type == "text")
   ```
2. When you save the assistant turn to history, save the **whole** `response.content`, not just the text string:
   ```python
   history.append({"role": "assistant", "content": response.content})
   ```
   The API expects its own thinking blocks back, unchanged, on later turns. The text is for showing the user; `response.content` is for the history.

### The cost of memory

Because you resend everything, turn 10 pays for turns 1–9 again as **input tokens**. `response.usage.input_tokens` climbs every turn. Over a whole conversation, total cost grows roughly *quadratically* with the number of turns. Real apps handle this by trimming old turns, summarizing them, or using prompt caching (later in the challenge).

## Exercises

Open `exercise.py`. It has 5 `TODO` sections. Do them in order and run the script after each one.

1. **Prove it's stateless.** Make two *separate* calls: first "My name is Alex and my favourite colour is green.", then (a brand-new call with a fresh `messages` list) "What's my name and favourite colour?". Print the second answer. It won't know.
2. **Fake the memory by hand.** One call whose `messages` list holds all three turns: your intro, an assistant reply you write yourself, and the question. Now it knows. (Fun bit: the assistant turn is just text *you* wrote. The model trusts that history completely, even though it never said it.)
3. **A reusable `chat()` helper.** Write `chat(history, user_text, system=None)`: append the user message, call the API, append `response.content` as the assistant turn, return just the text. Use it for a 3-turn conversation, then print each entry's role and block types to see what history looks like.
4. **System prompt.** Same helper, but pass `system="You are a grumpy pirate. Keep answers to 2 sentences."`. Have a 3-turn conversation and check the persona holds on turn 3, even though the system prompt never appears in `history`.
5. **Watch the tokens grow.** Run a 5-turn conversation and print `usage.input_tokens` and `usage.output_tokens` after each turn (have `chat()` also return the usage). Then print the total input tokens across all turns. Compare it with what you'd pay if every turn were a fresh one-shot call.

## Stretch goal (optional)

Build `chat_cli.py`: a real terminal chatbot that ties Day 2 and Day 3 together.

- Loop on `input("you> ")`, **stream** each reply (Day 2), then append `stream.get_final_message().content` to history.
- `/reset` clears history, `/history` prints how many turns and how many input tokens the last call used, `/quit` exits.
- **History trimming:** keep only the last N turns (say 6 messages). Watch out: after trimming, the list must still **start with a `user` message**. What happens to "remember my name" once the intro falls off the end?

## Reflection questions

- If the model is stateless, where does the "memory" actually live in ChatGPT/Claude.ai? What would you need to store in a database to let a user come back tomorrow and continue a chat?
- In exercise 2 you wrote the assistant's reply yourself and the model accepted it. What does that mean for trust? Could a user tamper with history if your app let the client send it?
- Exercise 5: why does cost grow faster than linearly over a long conversation? Name two ways to keep it under control.
- In Copilot Studio, who manages conversation state: you or the platform? What does it do when a conversation gets too long?

## Done when

- [ ] All 5 TODOs in `exercise.py` run without errors
- [ ] You can explain in your own words: why the API is stateless, why you append `response.content` (not just text), and why input tokens grow every turn
- [ ] You've answered the 4 reflection questions
- [ ] Check the box in the top-level `README.md` progress table

Solution reference is in `solution.py`. Try the exercises yourself first, and only peek if you're stuck for more than a few minutes.

> **Model note:** this day uses `claude-opus-5-5` with `output_config={"effort": "low"}`, because chat doesn't need deep thinking and low effort keeps it fast and cheap. For an even cheaper run, swap `MODEL` to `claude-haiku-5-5`; everything else works the same.
