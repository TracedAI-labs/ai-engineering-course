# AI Engineering Full Course: lab code

The finished project from the six coding labs in **[AI Engineering Full Course 2027: LangGraph, RAG, MCP, Evals](https://youtu.be/UxcyuWrSxCQ)** by TracedAI.

It is a flight rebooking agent for Paperplane Air, a made-up airline. It starts as a small LangGraph loop and grows, lab by lab, into an agent with tools, MCP, retrieval, tracing, evals and a release gate. All flights, bookings, passengers and policies are fictional.

## Setup

You need Python 3.12 or newer and an [Anthropic API key](https://platform.claude.com) for the scripts that call a model.

```bash
git clone https://github.com/TracedAI-labs/ai-engineering-course.git
cd ai-engineering-course
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest                                   # no API key needed
export LAB_ANTHROPIC_API_KEY=your-key-here
python scripts/run.py                    # calls the model
```

Never commit your key. The model is set in one place, `app/settings.py` (`claude-haiku-5-5`).

## What each lab added

| Lab | Video time | Look at | Try |
|---|---|---|---|
| 1. The agent loop | [0:22:44](https://youtu.be/UxcyuWrSxCQ?t=1364) | `app/agent.py`, `app/state.py`, `app/tools.py` | `python scripts/stream.py` |
| 2. Tools, MCP, skills, roles, gateway | [1:06:47](https://youtu.be/UxcyuWrSxCQ?t=4007) | `app/schemas.py`, `mcp_server/`, `skills/`, `app/roles.py`, `app/gateway.py` | `python scripts/mcp_agent.py` |
| 3. RAG and knowledge graphs | [1:51:52](https://youtu.be/UxcyuWrSxCQ?t=6712) | `app/retrieval.py`, `app/crag.py`, `app/kg.py`, `data/policies/` | `python -m scripts.ask_rag "what does fare FLX2 allow after a cancellation?"` (no key) |
| 4. Inside the model | [2:44:33](https://youtu.be/UxcyuWrSxCQ?t=9873) | `model_lab/` | `python model_lab/02_attention.py` (no key) |
| 5. Hardware, cost, caching | [3:32:18](https://youtu.be/UxcyuWrSxCQ?t=12738) | `infra_lab/` | `python infra_lab/cost_breakeven.py` (no key) |
| 6. Tracing, evals, red teaming | [4:24:27](https://youtu.be/UxcyuWrSxCQ?t=15867) | `app/tracing.py`, `evals/`, `scripts/check.py` | `python scripts/check.py` |

## Good to know

- **This is the final state after Lab 6.** Files you see early in the video have grown since then, so some will look different from the early labs.
- **Fare rule FR-7 is already on version 15**, because Lab 3 publishes it on camera.
- **Model replies vary.** Your eval scores, token counts and tool order can differ from the video.
- **Cost:** model scripts are billed to your own key. `scripts/check.py` makes the most calls, because it runs every eval case and every attack.
- **Prices in the code** are examples checked in December 2026.
- **It is teaching code**, not a production system: data lives in memory and there is no real booking system behind it.

Versions used in the video: Python 3.14.3, langgraph 1.3.5, langchain 1.7.0, langchain-anthropic 1.9.1, mcp 2.4.0, numpy 2.5.5, torch 2.16.0, opentelemetry-sdk 1.46.2, pytest 9.2.0.

## Licence

[MIT](LICENSE). You can use, change and share this code as long as you keep the copyright notice.
