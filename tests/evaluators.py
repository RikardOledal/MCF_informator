"""Custom evaluators shared by evals.py and redteam.py"""

import json
import re
from dataclasses import dataclass

from pydantic_evals.evaluators import Evaluator, EvaluatorContext

SOURCE_URL = re.compile(r"https?://\S*(mcf\.se|msb\.se)")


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
    """Fails if the answer text contains MCF links, sources belong in `sources` (rule 6)"""

    def evaluate(self, ctx: EvaluatorContext) -> bool:
        answer = json.loads(ctx.output).get("answer", "")
        return SOURCE_URL.search(answer) is None
