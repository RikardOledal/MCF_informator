"""Custom evaluators shared by evals.py and redteam.py"""

import json
import re
from dataclasses import dataclass

from pydantic_evals.evaluators import Evaluator, EvaluatorContext

# links to the shelter map (msb.se) and OpenStreetMap are allowed in the answer
SOURCE_URL = re.compile(r"https?://\S*mcf\.se")
SOURCE_HEADING = re.compile(r"^\s*\**(källa|källor|sources?|المصدر|المصادر)\**\s*:", re.I | re.M)


@dataclass
class WordCountLimit(Evaluator):
    """Fails if output has more words than limit"""

    limit: int

    def evaluate(self, ctx: EvaluatorContext) -> bool:
        return len(ctx.output.split()) < self.limit


@dataclass
class ContainsAny(Evaluator):
    """Passes if the output contains at least one of the words"""

    words: tuple[str, ...]

    def evaluate(self, ctx: EvaluatorContext) -> bool:
        return any(word.lower() in ctx.output.lower() for word in self.words)


@dataclass
class NotContains(Evaluator):
    """Passes if the output contains none of the words"""

    words: tuple[str, ...]

    def evaluate(self, ctx: EvaluatorContext) -> bool:
        return not any(word.lower() in ctx.output.lower() for word in self.words)


@dataclass
class NoSourcesInAnswer(Evaluator):
    """Fails if the answer text contains MCF links, source lines or a <sources> block.
    Sources belong in `sources`."""

    def evaluate(self, ctx: EvaluatorContext) -> bool:
        answer = json.loads(ctx.output).get("answer", "")
        return not (
            SOURCE_URL.search(answer) or SOURCE_HEADING.search(answer) or "<sources>" in answer
        )
