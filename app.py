#!/usr/bin/env python3
"""
Notes Assistant - a small AI app, traced by Amund.

It reads a short text and answers one question about it.
The model runs on your own Mac through Ollama, so it costs nothing.

WHY THIS APP
  It does one useful job, and it makes a real model call. So Amund can
  record the model name, the tokens and an outcome - not just a trace.

SETUP (once)
  python3 --version                     # 3.11 or newer
  pip install "amund[openai]"           # the OpenAI-style client, pointed at Ollama
  Install Ollama from ollama.com, then open the app.
  ollama pull llama3.2                  # about 2 GB, one time
  export AMUND_API_KEY="..."            # from Amund onboarding

RUN
  python3 app.py
  python3 app.py sample.txt "What is the budget?"
  python3 app.py sample.txt "What is the colour of the logo?" --fail

  To use a cloud model instead of Ollama, set a key and add --openai:
  export OPENAI_API_KEY="sk-..."
  python3 app.py --openai

WHAT TO LOOK FOR IN AMUND
  Traces -> agent "notes-assistant" -> one model call with the model name
  and tokens. Cost may show as a dash: a model that runs on your own
  machine has no price. A dash is correct here, not a bug. Please check
  that it does not show $0.00 - that would be the bug.
"""

import os
import sys

AGENT = os.environ.get("AMUND_AGENT", "notes-assistant")
LOCAL_URL = "http://localhost:11434/v1"
LOCAL_MODEL = os.environ.get("APP_MODEL", "llama3.2")   # or qwen2.5:3b, mistral
CLOUD_MODEL = "gpt-4o-mini"
HERE = os.path.dirname(os.path.abspath(__file__))


def read_text(path):
    full = path if os.path.isabs(path) else os.path.join(HERE, path)
    with open(full, "r", encoding="utf-8") as f:
        return f.read().strip()


def need(name, hint):
    value = os.environ.get(name, "").strip()
    if not value:
        print("PROBLEM: %s is not set in this terminal window." % name)
        print(hint)
        sys.exit(1)
    return value


def main():
    use_openai = "--openai" in sys.argv
    force_fail = "--fail" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]

    path = args[0] if len(args) > 0 else "sample.txt"
    question = args[1] if len(args) > 1 else "What is the deadline, and who owns it?"

    need("AMUND_API_KEY", 'Mac/Linux:  export AMUND_API_KEY="your-key"')
    if use_openai:
        need("OPENAI_API_KEY", 'Mac/Linux:  export OPENAI_API_KEY="sk-..."')

    try:
        import amund
    except ImportError:
        print('PROBLEM: the "amund" package is not installed.')
        print('Run:  pip install "amund[openai]"')
        sys.exit(1)

    # Amund first: it reads AMUND_API_KEY and turns on tracing.
    amund.init()

    # Imported after init, so Amund can patch this client.
    from openai import OpenAI

    if use_openai:
        model = CLOUD_MODEL
        client = OpenAI()
        place = "OpenAI"
    else:
        model = LOCAL_MODEL
        # Ollama speaks the same language as OpenAI. The key can be any word.
        client = OpenAI(base_url=LOCAL_URL, api_key="ollama")
        place = "Ollama on this Mac (%s)" % LOCAL_URL

    text = read_text(path)

    print("App:      %s" % AGENT)
    print("File:     %s (%d chars)" % (path, len(text)))
    print("Question: %s" % question)
    print("Model:    %s via %s" % (model, place))
    print("")

    with amund.run(AGENT) as r:
        try:
            resp = client.chat.completions.create(
                model=model,
                temperature=0,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You answer questions about the text the user gives you. "
                            "Be brief: two sentences at most. If the answer is not in "
                            "the text, reply only with: NOT IN TEXT."
                        ),
                    },
                    {
                        "role": "user",
                        "content": "Text:\n%s\n\nQuestion: %s" % (text, question),
                    },
                ],
            )
        except Exception as exc:
            # A failed model call is still a run. Record it as failed.
            r.set_outcome(success=False, outcome="model_error")
            amund.flush()
            print("The model call failed: %s" % exc)
            if not use_openai:
                print("")
                print("Is Ollama running? Open the Ollama app, or run: ollama serve")
                print("Is the model there? Run: ollama list")
            print("The failed run is recorded in Amund under '%s'." % AGENT)
            sys.exit(1)

        answer = (resp.choices[0].message.content or "").strip()
        found = bool(answer) and "NOT IN TEXT" not in answer.upper()
        success = found and not force_fail
        outcome = "answered" if success else "not_in_text"

        r.set_outcome(success=success, outcome=outcome)

        if getattr(resp, "usage", None):
            print("Tokens:   %s in, %s out" % (
                resp.usage.prompt_tokens, resp.usage.completion_tokens))

    amund.flush()  # short script: send before the process exits

    print("Answer:   %s" % (answer if answer else "(empty)"))
    print("Outcome:  %s" % outcome)
    print("")
    print("NOW DO THIS:")
    print("1. Open Amund -> Traces. Find the run '%s' from just now." % AGENT)
    print("2. Open it. It must show one model call with the model name and tokens.")
    print("3. Cost: a dash is correct for a local model. $0.00 is a bug.")
    print("4. The outcome word must match: %s" % outcome)
    print("5. Write down anything that surprises you. That is the test.")


if __name__ == "__main__":
    main()
