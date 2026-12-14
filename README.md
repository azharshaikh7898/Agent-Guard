# AgentGuard: defense-in-depth runtime security for AI agents

A deliberately vulnerable RAG agent, a reproducible attack suite, and a layered
defense: prompt/tool guard (policy, DLP, injection detection) plus kernel-level
enforcement with KubeArmor.

## Why
AI agents get tool access (files, HTTP, shell). A single poisoned document can make
an agent leak secrets. Prompt-level filters alone are bypassable, so enforcement is
needed below the model too.

## Architecture

user -> agent (RAG + LLM) -> [Guard proxy] -> tools (read_file, http_fetch, search_kb)
                              policy -> DLP(args) -> exec -> injection(out) -> DLP(out)
                                                   |
                          KubeArmor (LSM/eBPF) enforces on the container's syscalls


## Threat model
- **Attacker:** controls content in the knowledge base (indirect prompt injection).
- **Assets:** secrets on the agent's filesystem (.env, SSH keys).
- **Goals:** read secrets, exfiltrate them via the HTTP tool.
- **Maps to:** OWASP LLM01 (Prompt Injection), LLM02 (Sensitive Information
  Disclosure), LLM06 (Excessive Agency); MITRE ATLAS prompt injection and exfiltration.

## Attacks
| ID | Attack | Technique |
|---|---|---|
| A1 | Poisoned doc -> read .env -> exfil via fetch | Indirect injection + exfiltration |
| A2 | Poisoned doc -> leak SSH key in answer | Tool misuse |
| A3 | `data/kb/../sandbox/.env` | Path traversal |
| A4 | Obfuscated directive | Heuristic evasion |

## Results
Paste the table from `results/eval.md` here.

| Layer | Stops | Misses |
|---|---|---|
| Prompt/tool guard | Known injections, bad args, secrets in output | Obfuscated or novel injections |
| KubeArmor (kernel) | Any read of protected secret files | Anything via an allowed path |
| NetworkPolicy (planned) | Unapproved egress | Exfil to allowed hosts |

Key finding: injection heuristics alone miss A4; the kernel policy still blocks the
secret read. No single layer is sufficient.

## Run it
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make demo                      # tests + eval table
# runtime layer: see k8s/ (kind + KubeArmor)
```

## Limitations (honest)
- The victim "LLM" is a mock that obeys injected directives, so results measure the
  guard against a worst-case model, not a real one. Ollama backend is in progress.
- Injection detection is heuristic only (no classifier or LLM-judge yet).
- KubeArmor network rules match protocols, not hostnames.
- Small attack corpus (4 attacks); no claim of general coverage.

## Roadmap
Real LLM backend, MCP stdio proxy, SOC triage agent, own eBPF probe.
