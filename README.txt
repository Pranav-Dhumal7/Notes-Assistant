NOTES ASSISTANT - a small AI app, traced by Amund
=================================================

What it does
------------
You give it a short text and a question. It sends both to a model that
runs on your own Mac (through Ollama), and prints the answer. If the
answer is not in the text, the model must say "NOT IN TEXT", and the app
records that run as not successful. Each run is one real model call, so
Amund gets a model name, tokens and an outcome.

It costs nothing: the model runs on your Mac, not on a paid service.

Files
-----
app.py       the app
sample.txt   a short text to test with

Names to use
------------
Folder:        notes-assistant
App name:      Notes Assistant
Agent name:    notes-assistant   (this is the word Amund shows in Traces)

Why these names: the app does one clear job, so the name says the job.
Keep the folder name, the app name and the agent name the same. Then a
reader of the report can match the code, the screen and the trace without
any guessing. Do not use "test" or "demo" in the name - you are showing
a real app.

To use a different agent name, set it once:
    export AMUND_AGENT="my-agent-name"

Part 1 - Install (once)
-----------------------
1. Check Python:  python3 --version
   You need 3.11 or newer. If it is older, install Python from python.org.

2. Install Ollama from ollama.com. Open the app after the install.
   On a Mac you can also run:  brew install ollama

3. Download one model (about 2 GB, one time):
       ollama pull llama3.2
   Other small models that work well:  qwen2.5:3b   mistral   phi3
   List what you have:  ollama list

4. Go into this folder:  cd path/to/notes-assistant

5. Install the app's Python parts:
       pip install "amund[openai]"
   Yes, this uses the OpenAI package. Do not worry: the package is only
   the client. app.py points it at your Mac, so no OpenAI account, key
   or payment is used.

Part 2 - Key (once per terminal window)
---------------------------------------
6. Amund key: it is on the Amund onboarding screen, or in workspace
   settings. If you lost it, rotate it and use the new one.

7. Set it:
       export AMUND_API_KEY="your-key"
   This key lives only in this terminal window. Close the window and you
   must set it again.

Part 3 - Run
------------
8. Check that Ollama answers:
       curl http://localhost:11434/v1/models
   You should see a list with llama3.2 in it.

9. Run the app:
       python3 app.py
   It reads sample.txt and asks: "What is the deadline, and who owns it?"
   It prints the answer, the tokens and the outcome.

10. Run it with your own question:
       python3 app.py sample.txt "What is the budget?"

11. Run it once where the answer is missing:
       python3 app.py sample.txt "What is the colour of the logo?" --fail
    The model should answer NOT IN TEXT, and the outcome becomes
    not_in_text.

12. Optional: use a paid cloud model instead, for one run:
       export OPENAI_API_KEY="sk-..."
       python3 app.py --openai

Part 4 - Connect Amund (already in the code)
--------------------------------------------
The connection is these lines, and they are in app.py:

    import amund
    amund.init()                             # reads AMUND_API_KEY
    with amund.run("notes-assistant") as r:
        ...  the model call  ...
        r.set_outcome(success=True, outcome="answered")
    amund.flush()                            # send before the end

amund.init() reads the key and finds the installed AI packages. It then
turns on tracing for them. Here that package is openai, which app.py
points at Ollama. You do not wrap the model call by hand.

Two rules that stop most problems:
  - Call amund.init() before you create the model client.
  - Call amund.flush() before a short program ends, or the last data is lost.

Part 5 - Check it worked
------------------------
13. Open the Amund dashboard, then Traces.
14. Find the run notes-assistant from just now. Open it.
15. You should see one model call, with the model name llama3.2 and a
    token count.
16. Cost: a dash is correct here. A local model has no price. If the
    screen shows $0.00, that is a bug - write it down.
17. The outcome word must match what the app printed.

Write down anything that surprised you. That is the test result.

If something fails
------------------
"No module named amund"        -> pip install "amund[openai]" again
"AMUND_API_KEY is not set"     -> export the key in THIS window
Connection refused, port 11434 -> Ollama is not running. Open the app,
                                  or run: ollama serve
"model not found"              -> ollama pull llama3.2
403, error code: 1010          -> this app does not hit that. It uses the
                                  Amund SDK, not a hand-written sender.
No trace in Amund              -> the Amund key is wrong, or this app's
                                  key belongs to another workspace
Cost shows $0.00               -> a real finding. Note it and send it.

What to send me
---------------
After the run, send me:
  - the screenshot of the trace
  - the answer, the token count and the outcome word
  - the cost field as you see it
  - anything that looked wrong

I will add it to the report as the AI app that Amund was used in, and
rebuild the PDF for submission.
