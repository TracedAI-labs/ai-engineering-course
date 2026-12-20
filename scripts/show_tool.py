"""Show what the model sees of a tool, and what it sends back.

Run from the project root: python -m scripts.show_tool
"""
import json

from langchain_core.utils.function_calling import convert_to_openai_tool

from app.llm import get_model
from app.tools import get_booking


def main() -> None:
    print("Schema sent to the model:")
    print(json.dumps(convert_to_openai_tool(get_booking), indent=2))

    llm = get_model().bind_tools([get_booking])
    response = llm.invoke("PP214 was cancelled, my booking code is PPX7Q2")
    print("\nTool calls in the response:")
    print(response.tool_calls)


if __name__ == "__main__":
    main()
