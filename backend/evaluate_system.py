"""
=============================================================
 PERSONAL AI RESEARCH AGENT – NUMERICAL EVALUATION SUITE
 Pure HTTP-based (no direct backend imports needed)
=============================================================
Run with: venv\Scripts\python evaluate_system.py
Requires: Backend running on http://localhost:8000
=============================================================
"""

import sys, io, os, json, time, statistics, re, threading
from datetime import datetime
import requests

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

BASE_URL      = "http://localhost:8000"
EVAL_USER     = "eval-user-001"
EVAL_SESSION  = "eval-session"
EVAL_NOTEBOOK = "eval-notebook-001"
results_log   = {}

SEP  = "=" * 65
SEP2 = "-" * 65

def section(t):
    print(f"\n{SEP}\n  {t}\n{SEP}", flush=True)

def sub(t):
    print(f"\n{SEP2}\n  {t}\n{SEP2}", flush=True)

# ── helpers ──────────────────────────────────────────────────────────────────
def register_eval_user():
    try:
        r = requests.post(f"{BASE_URL}/auth/register",
                          json={"username": EVAL_USER, "password": "eval123456",
                                "display_name": "Eval Bot"}, timeout=10)
    except Exception:
        pass  # already exists is fine

def timed_query(query, session_id=None, notebook_id=EVAL_NOTEBOOK, timeout=90):
    sid = session_id or f"{EVAL_SESSION}-{int(time.time()*1000)}"
    t0  = time.perf_counter()
    try:
        r = requests.post(f"{BASE_URL}/query/",
                          json={"user_id": EVAL_USER, "session_id": sid,
                                "notebook_id": notebook_id, "query": query},
                          timeout=timeout)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        if r.status_code == 200:
            d      = r.json()
            result = d.get("result", {})
            if isinstance(result, dict):
                ans = result.get("answer", result.get("response", str(result)))
            else:
                ans = str(result)
            return {"ok": True, "ms": ms, "answer": ans,
                    "grounded": d.get("metadata", {}).get("grounded", False),
                    "sources": d.get("metadata", {}).get("source_count", 0)}
        return {"ok": False, "ms": ms, "error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"ok": False, "ms": round((time.perf_counter() - t0)*1000, 1), "error": str(e)}

def rouge1(ref, hyp):
    r = set(re.findall(r'\b\w+\b', ref.lower()))
    h = set(re.findall(r'\b\w+\b', hyp.lower()))
    return round(len(r & h) / len(r), 4) if r else 0.0

# ── STEP 0: Health ────────────────────────────────────────────────────────────
section("STEP 0: HEALTH CHECK + SETUP")
try:
    r = requests.get(f"{BASE_URL}/health", timeout=5)
    assert r.status_code == 200
    print("  Server: ONLINE", flush=True)
    register_eval_user()
    print("  Auth:   eval user ready", flush=True)
except Exception as e:
    print(f"  ERROR: {e}\n  Start: cd backend && uvicorn app.main:app --port 8000")
    sys.exit(1)

# ── STEP 1: Document Ingest ───────────────────────────────────────────────────
section("STEP 1: DOCUMENT INGEST & INDEXING")

DOC = """
PERSONAL AI AGENT – EVALUATION REFERENCE DOCUMENT
===================================================

Section 1: Retrieval-Augmented Generation (RAG)
RAG combines a dense retriever with a large language model generator.
The retriever uses FAISS (Facebook AI Similarity Search) with cosine similarity.
Key steps: (1) query encoding, (2) top-K chunk retrieval, (3) prompt augmentation,
(4) grounded answer generation. RAG reduces hallucinations by 60-80% over vanilla LLMs.
Standard metrics: Precision@K, MRR (Mean Reciprocal Rank), nDCG.

Section 2: Multi-LLM Swarm Architecture
The swarm fires 4 models in parallel: LLaMA-3.1-8B, Mixtral-8x7B, Gemma-2-9B, Gemini-2.5-Flash.
A Judge LLM (LLaMA-3.1 via Groq) synthesises the final answer.
Parallel execution reduces total latency overhead compared to sequential multi-model pipelines.
Swarm consensus improves factual accuracy and reduces single-model bias.

Section 3: Memory Architecture
Thread Memory: short-term session context stored in Redis with a 10-message window.
Auto-Summarization: triggered when thread exceeds 10 messages, compresses history.
Research State: promoted from summaries into notebook-level persistent knowledge.
Compression ratio: approximately 5:1 (summary length vs original thread length).

Section 4: Authentication & Security
JWT tokens with HS256 algorithm, 30-day expiry for user convenience.
Passwords hashed with bcrypt (cost factor 12) before storage.
User isolation: each notebook is scoped per user_id, preventing cross-user data access.

Section 5: System Performance
Groq hardware delivers sub-second inference for 8B parameter models.
FAISS inner-product search over 1000 chunks completes in under 5 milliseconds.
The system handles concurrent queries via FastAPI async architecture.
Typical end-to-end response time: 2-8 seconds depending on query complexity.
"""

DOC_PATH = "eval_ref_doc.txt"
with open(DOC_PATH, "w", encoding="utf-8") as f:
    f.write(DOC)

t0 = time.perf_counter()
with open(DOC_PATH, "rb") as f:
    resp = requests.post(f"{BASE_URL}/ingest/upload",
                         files={"file": ("eval_ref_doc.txt", f, "text/plain")},
                         data={"user_id": EVAL_USER, "notebook_id": EVAL_NOTEBOOK,
                               "session_id": f"{EVAL_SESSION}-ingest"},
                         timeout=120)
ingest_ms = round((time.perf_counter() - t0) * 1000, 1)

if resp.status_code == 200 and resp.json().get("status") == "ingested":
    print(f"  Ingest: SUCCESS in {ingest_ms} ms", flush=True)
    results_log["ingest_ms"] = ingest_ms
    time.sleep(4)  # let FAISSindexing settle

    cr = requests.get(f"{BASE_URL}/memory/chunks",
                      params={"notebook_id": EVAL_NOTEBOOK}, timeout=10)
    chunks = cr.json().get("chunk_count", 0) if cr.status_code == 200 else 0
    print(f"  Chunks indexed: {chunks}", flush=True)
    results_log["chunks_indexed"] = chunks
else:
    print(f"  Ingest FAILED: {resp.status_code} – {resp.text[:200]}")
    results_log["ingest_ms"] = ingest_ms
    results_log["chunks_indexed"] = 0

# ── STEP 2: System Latency per Query Type ─────────────────────────────────────
section("STEP 2: RESPONSE LATENCY BY QUERY TYPE")

LATENCY_TESTS = {
    "RAG / Document Query":  [
        "What does the document say about RAG and FAISS?",
        "According to the document, how does the swarm architecture work?",
        "What is the memory compression ratio mentioned in the document?",
    ],
    "Web Search Query": [
        "search latest news about artificial intelligence 2025",
        "find recent developments in large language models",
    ],
    "General Knowledge": [
        "What is gradient descent in simple terms?",
        "What is an API?",
        "Explain what Redis is used for.",
    ],
}

latency_results = {}
all_latencies   = []

for qtype, queries in LATENCY_TESTS.items():
    sub(f"Query Type: {qtype}")
    lats = []
    for i, q in enumerate(queries, 1):
        res = timed_query(q, session_id=f"lat-{qtype[:4]}-{i}")
        lats.append(res["ms"])
        all_latencies.append(res["ms"])
        status = "OK" if res["ok"] else f"FAIL ({res.get('error','')[:40]})"
        print(f"  Q{i}: {res['ms']:>7} ms | {status}", flush=True)
        time.sleep(1.5)

    avg = round(statistics.mean(lats), 1)
    mn  = round(min(lats), 1)
    mx  = round(max(lats), 1)
    print(f"\n  → Avg: {avg} ms | Min: {mn} ms | Max: {mx} ms", flush=True)
    latency_results[qtype] = {"avg_ms": avg, "min_ms": mn, "max_ms": mx,
                               "samples": len(lats)}

overall_avg = round(statistics.mean(all_latencies), 1)
overall_p95 = round(sorted(all_latencies)[int(len(all_latencies)*0.95)], 1)
print(f"\n  Overall Avg Latency: {overall_avg} ms", flush=True)
print(f"  P95 Latency:         {overall_p95} ms", flush=True)
results_log["latency"] = latency_results
results_log["overall_avg_ms"]   = overall_avg
results_log["overall_p95_ms"]   = overall_p95

# ── STEP 3: RAG Grounding Rate & Precision@3 ───────────────────────────────────
section("STEP 3: RAG GROUNDING RATE & PRECISION@3")

K = 3
RAG_TESTS = [
    ("According to the uploaded file, what are the key steps of RAG?",
     ["encoding", "retrieval", "augmentation", "generation", "faiss", "chunk"]),
    ("What does the document say about JWT authentication?",
     ["jwt", "hs256", "bcrypt", "token", "expiry", "30"]),
    ("What is the auto-summarization threshold mentioned in the document?",
     ["10", "messages", "thread", "summary", "compression"]),
    ("According to the document, what is the typical response time of the system?",
     ["2", "8", "seconds", "groq", "async", "fastapi"]),
    ("From the document, how many LLMs are in the swarm and which ones?",
     ["llama", "mixtral", "gemma", "gemini", "4", "parallel"]),
]

rag_p_scores = []
grounded_n   = 0
rag_lats     = []

for i, (q, kws) in enumerate(RAG_TESTS, 1):
    res = timed_query(q, session_id=f"rag-eval-{i}")
    rag_lats.append(res["ms"])
    if res["ok"]:
        if res["grounded"]: grounded_n += 1
        hits = sum(1 for kw in kws if kw.lower() in res["answer"].lower())
        pk   = round(hits / min(K, len(kws)), 3)
        rag_p_scores.append(pk)
        print(f"  Q{i}: Grounded={res['grounded']} | Sources={res['sources']} | "
              f"Hits={hits}/{len(kws)} | P@{K}={pk:.3f} | {res['ms']} ms", flush=True)
    else:
        rag_p_scores.append(0.0)
        print(f"  Q{i}: FAILED – {res.get('error','')[:60]}", flush=True)
    time.sleep(2)

grounding_rate = round(grounded_n / len(RAG_TESTS), 4)
avg_pk         = round(statistics.mean(rag_p_scores), 4)
avg_rag_lat    = round(statistics.mean(rag_lats), 1)
print(f"\n  Grounding Rate:  {grounding_rate:.2%} ({grounded_n}/{len(RAG_TESTS)})", flush=True)
print(f"  Avg Precision@{K}: {avg_pk:.4f}", flush=True)
print(f"  Avg RAG Latency:  {avg_rag_lat} ms", flush=True)
results_log["grounding_rate"] = grounding_rate
results_log["avg_precision_k"] = avg_pk
results_log["avg_rag_latency_ms"] = avg_rag_lat

# ── STEP 4: ROUGE-1 Recall ────────────────────────────────────────────────────
section("STEP 4: ROUGE-1 RECALL SCORE")

ROUGE_TESTS = [
    ("What does the document say about RAG reducing hallucinations?",
     "RAG reduces hallucinations by 60-80% over vanilla LLMs using FAISS retrieval."),
    ("According to the document, what happens in auto-summarization?",
     "Auto-summarization triggers when thread exceeds 10 messages, compresses history, "
     "promotes research state to notebook."),
    ("What security does the system use for passwords?",
     "Passwords are hashed with bcrypt cost factor 12 before storage with JWT HS256 tokens."),
]

rouge_scores = []
for i, (q, ref) in enumerate(ROUGE_TESTS, 1):
    res = timed_query(q, session_id=f"rouge-{i}")
    if res["ok"] and res["answer"]:
        sc = rouge1(ref, res["answer"])
        rouge_scores.append(sc)
        print(f"  Q{i}: ROUGE-1={sc:.4f} | {res['ms']} ms | Grounded={res['grounded']}", flush=True)
    else:
        rouge_scores.append(0.0)
        print(f"  Q{i}: FAILED", flush=True)
    time.sleep(2)

avg_rouge = round(statistics.mean(rouge_scores), 4)
print(f"\n  Average ROUGE-1: {avg_rouge:.4f}", flush=True)
results_log["rouge1_scores"] = rouge_scores
results_log["avg_rouge1"] = avg_rouge

# ── STEP 5: Planner Accuracy ──────────────────────────────────────────────────
section("STEP 5: PLANNER ACCURACY (TOOL SELECTION)")

PLAN_TESTS = [
    ("search latest AI breakthroughs 2025",              False, "WebSearch"),
    ("find the most recent papers online about LLMs",    False, "WebSearch"),
    ("from the document, what is the FAISS search time?",True,  "RAG"),
    ("in the uploaded file, what does section 3 cover?", True,  "RAG"),
    ("What is machine learning?",                        True,  "Default RAG+Swarm"),
]

correct = 0
plan_rows = []
for i, (q, exp_grounded, intent) in enumerate(PLAN_TESTS, 1):
    res  = timed_query(q, session_id=f"plan-{i}", timeout=60)
    got  = res.get("grounded", False)
    ok   = got == exp_grounded if res["ok"] else False
    if ok: correct += 1
    mark = "PASS" if ok else "FAIL"
    print(f"  [{mark}] {intent}: expected grounded={exp_grounded}, got={got} | {res.get('ms')} ms", flush=True)
    plan_rows.append({"intent": intent, "expected": exp_grounded, "got": got, "correct": ok})
    time.sleep(2)

plan_acc = round(correct / len(PLAN_TESTS), 4)
print(f"\n  Planning Accuracy: {plan_acc:.2%} ({correct}/{len(PLAN_TESTS)})", flush=True)
results_log["planning_accuracy"] = plan_acc
results_log["planning_details"] = plan_rows

# ── STEP 6: Swarm vs Single Latency ──────────────────────────────────────────
section("STEP 6: SWARM (4-LLM) vs SINGLE-LLM LATENCY")

# Swarm queries: use "search" prefix to trigger web_search_tool (fast path via swarm)
SWARM_Qs = [
    "search What is transformer architecture in AI?",
    "search Explain retrieval augmented generation",
]
SINGLE_Qs = [
    "What is transformer architecture in AI?",
    "Explain retrieval augmented generation",
]

print("  [Single LLM queries - no swarm]", flush=True)
single_lats = []
for i, q in enumerate(SINGLE_Qs, 1):
    # direct single query (planner routes to single LLM no aggregator for general)
    res = timed_query(q, session_id=f"single-{i}", timeout=60)
    single_lats.append(res["ms"])
    print(f"  Q{i}: {res['ms']} ms | ok={res['ok']}", flush=True)
    time.sleep(2)

print("\n  [Swarm queries - triggers aggregator_tool]", flush=True)
swarm_lats = []
for i, q in enumerate(SWARM_Qs, 1):
    res = timed_query(q, session_id=f"swarm-{i}", timeout=120)
    swarm_lats.append(res["ms"])
    print(f"  Q{i}: {res['ms']} ms | ok={res['ok']}", flush=True)
    time.sleep(2)

s_avg = round(statistics.mean(single_lats), 1) if single_lats else None
w_avg = round(statistics.mean(swarm_lats),  1) if swarm_lats  else None
factor = round(w_avg / s_avg, 2) if s_avg and w_avg else None

print(f"\n  Single LLM avg:  {s_avg} ms", flush=True)
print(f"  Swarm avg:       {w_avg} ms", flush=True)
print(f"  Overhead factor: {factor}×", flush=True)
results_log["single_avg_ms"] = s_avg
results_log["swarm_avg_ms"]  = w_avg
results_log["swarm_overhead"] = factor

# ── STEP 7: Throughput ────────────────────────────────────────────────────────
section("STEP 7: SYSTEM THROUGHPUT")

THROUGHPUT_Qs = [
    "What is machine learning?",
    "Define neural network.",
    "What is gradient descent?",
    "Explain overfitting in ML.",
    "What is transfer learning?",
]

print(f"  Sending {len(THROUGHPUT_Qs)} queries sequentially...", flush=True)
t_start = time.perf_counter()
success = 0
for i, q in enumerate(THROUGHPUT_Qs, 1):
    res = timed_query(q, session_id=f"tp-{i}", timeout=60)
    if res["ok"]: success += 1
    print(f"  Q{i}: {res['ms']} ms | {'OK' if res['ok'] else 'FAIL'}", flush=True)

total_sec = round(time.perf_counter() - t_start, 2)
qps       = round(success / total_sec, 4)
print(f"\n  Total time:   {total_sec} s", flush=True)
print(f"  Success rate: {success}/{len(THROUGHPUT_Qs)}", flush=True)
print(f"  Throughput:   {qps} queries/sec", flush=True)
results_log["throughput_qps"]  = qps
results_log["throughput_total"]= total_sec
results_log["success_rate"]    = round(success / len(THROUGHPUT_Qs), 4)

# ── STEP 8: Answer Compression Ratio ──────────────────────────────────────────
section("STEP 8: ANSWER LENGTH & COMPRESSION RATIO")

CTX_SIZE = len(DOC)
COMP_Qs  = [
    "Summarize the entire document in one paragraph.",
    "What are the 5 key sections of the document?",
    "List the main performance numbers mentioned.",
]

ans_lens = []
for i, q in enumerate(COMP_Qs, 1):
    res = timed_query(q, session_id=f"comp-{i}", timeout=60)
    if res["ok"]:
        al = len(res["answer"])
        ans_lens.append(al)
        print(f"  Q{i}: Answer={al} chars | ratio={round(al/CTX_SIZE,4)}", flush=True)
    time.sleep(1.5)

avg_ans  = round(statistics.mean(ans_lens), 1) if ans_lens else 0
comp_rat = round(avg_ans / CTX_SIZE, 4) if CTX_SIZE else 0
print(f"\n  Context size:       {CTX_SIZE} chars", flush=True)
print(f"  Avg answer length:  {avg_ans} chars", flush=True)
print(f"  Compression ratio:  {comp_rat:.4f}", flush=True)
results_log["context_chars"]  = CTX_SIZE
results_log["avg_answer_chars"]= avg_ans
results_log["compression_ratio"]= comp_rat

# ── FINAL REPORT ─────────────────────────────────────────────────────────────
section("FINAL EVALUATION REPORT")
print(f"  Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)

W = 65
def row(label, value, unit=""):
    val = f"{value} {unit}".strip() if value is not None else "N/A"
    print(f"  {label:<38} {val:>20}", flush=True)

print(f"\n{'━'*W}")
print("  TABLE 1: RESPONSE LATENCY BY QUERY TYPE")
print(f"{'━'*W}")
print(f"  {'Query Type':<35} {'Avg (ms)':>8} {'Min (ms)':>8} {'Max (ms)':>8}")
print(f"  {'-'*59}")
for qt, d in latency_results.items():
    print(f"  {qt:<35} {d['avg_ms']:>8} {d['min_ms']:>8} {d['max_ms']:>8}", flush=True)
print(f"  {'Overall Average':<35} {overall_avg:>8}", flush=True)
print(f"  {'P95 Latency':<35} {overall_p95:>8}", flush=True)

print(f"\n{'━'*W}")
print("  TABLE 2: RAG RETRIEVAL QUALITY")
print(f"{'━'*W}")
row("Chunks Indexed",             results_log.get("chunks_indexed"))
row("Document Ingest Time",       results_log.get("ingest_ms"),        "ms")
row("Avg RAG Query Latency",      results_log.get("avg_rag_latency_ms"),"ms")
row("Grounding Rate",             f"{grounding_rate:.2%}")
row(f"Avg Precision@{K}",         f"{avg_pk:.4f}")
row("Avg ROUGE-1 Recall",         f"{avg_rouge:.4f}")

print(f"\n{'━'*W}")
print("  TABLE 3: SYSTEM-LEVEL PERFORMANCE")
print(f"{'━'*W}")
row("Planning Accuracy",          f"{plan_acc:.2%}")
row("Throughput",                 results_log.get("throughput_qps"),   "q/s")
row("Success Rate",               f"{results_log.get('success_rate',0):.2%}")
row("Avg Answer Length",          results_log.get("avg_answer_chars"),  "chars")
row("Answer Compression Ratio",   results_log.get("compression_ratio"))

print(f"\n{'━'*W}")
print("  TABLE 4: SWARM vs. SINGLE LLM")
print(f"{'━'*W}")
row("Single LLM Avg Latency",     results_log.get("single_avg_ms"),    "ms")
row("Swarm (4-LLM) Avg Latency",  results_log.get("swarm_avg_ms"),     "ms")
row("Latency Overhead Factor",    results_log.get("swarm_overhead"),    "×")

# Save JSON
out = "evaluation_results.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(results_log, f, indent=2)
print(f"\n  Full results saved → {out}", flush=True)

# Cleanup
if os.path.exists(DOC_PATH):
    os.remove(DOC_PATH)

print(f"\n{'='*W}")
print("  EVALUATION COMPLETE")
print(f"{'='*W}\n", flush=True)
