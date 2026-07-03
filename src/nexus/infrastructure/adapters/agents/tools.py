"""Built-in agent tools implementing the ``Tool`` port."""

from __future__ import annotations

import json


class UppercaseTool:
    name = "uppercase"
    description = "Return the argument in upper case."

    async def run(self, argument: str) -> str:
        return argument.upper()


class WordCountTool:
    name = "word_count"
    description = "Return the number of whitespace-separated words as JSON."

    async def run(self, argument: str) -> str:
        return json.dumps({"words": len(argument.split())})
