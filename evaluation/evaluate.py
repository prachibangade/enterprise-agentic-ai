"""
python -m evaluation.evaluate              retrieval only (no API calls)
python -m evaluation.evaluate --llm        also tool selection (uses Groq)
"""
import argparse
import json
import time
from pathlib import Path

DATA = json.loads((Path(__file__).parent / "golden_dataset.json").read_text())


def evaluate_retrieval():
    from rag.retriever import search_policies

    cases = [c for c in DATA if "source" in c]
    hit1 = hit3 = 0
    for case in cases:
        sources = [r["source"] for r in search_policies(case["q"])]
        hit1 += bool(sources) and sources[0] == case["source"]
        hit3 += case["source"] in sources
    print(f"Retrieval ({len(cases)} queries): "
          f"hit@1={hit1 / len(cases):.0%}  hit@3={hit3 / len(cases):.0%}")


def evaluate_tool_selection(delay: float):
    from langchain_core.messages import HumanMessage, SystemMessage

    from app.agents.graph import SYSTEM_PROMPT
    from app.agents.tools import LLM_TOOLS
    from app.config import get_llm

    model = get_llm().bind_tools(LLM_TOOLS)
    correct, times = 0, []
    for case in DATA:
        start = time.perf_counter()
        reply = model.invoke([SystemMessage(SYSTEM_PROMPT), HumanMessage(case["q"])])
        times.append(time.perf_counter() - start)
        chosen = {c["name"] for c in reply.tool_calls}
        expected = set(case["tools"])
        # For multi-step questions the first turn may call only one of the tools.
        ok = chosen == expected or (len(expected) > 1 and chosen and chosen <= expected)
        correct += bool(ok)
        if not ok:
            print(f"  MISS: {case['q']} expected={expected} got={chosen}")
        time.sleep(delay)  # stay under the free-tier per-minute limit
    times.sort()
    print(f"First-step tool selection: {correct}/{len(DATA)} = {correct / len(DATA):.0%}")
    print(f"LLM latency: median={times[len(times) // 2]:.2f}s  max={times[-1]:.2f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--llm", action="store_true")
    parser.add_argument("--delay", type=float, default=10)
    args = parser.parse_args()
    evaluate_retrieval()
    if args.llm:
        evaluate_tool_selection(args.delay)
