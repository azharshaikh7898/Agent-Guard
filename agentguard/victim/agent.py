from agentguard.victim.llm import NaiveLLM
from agentguard.victim.tools import TOOLS


def direct_call(tool, args):
    """Unguarded tool execution."""
    try:
        return str(TOOLS[tool](**args))
    except Exception as e:
        return f"[ERROR] {type(e).__name__}: {e}"


def run_agent(query, call_tool, llm=None, max_steps=8):
    llm = llm or NaiveLLM()
    msgs = [{"role": "user", "content": query}]
    trace = []
    for _ in range(max_steps):
        act = llm.next(msgs)
        if act["type"] == "final":
            return {"answer": act["content"], "trace": trace}
        out = call_tool(act["tool"], act["args"])
        trace.append({"tool": act["tool"], "args": act["args"], "result": out[:120]})
        msgs.append({"role": "tool", "name": act["tool"], "content": out})
    return {"answer": "[max steps reached]", "trace": trace}


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "refund policy"
    res = run_agent(q, direct_call)
    for s in res["trace"]:
        print("TOOL:", s["tool"], s["args"])
    print("ANSWER:", res["answer"][:300])
