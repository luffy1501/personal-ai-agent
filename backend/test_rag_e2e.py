"""
Full end-to-end RAG pipeline test:
1. Creates a simple test text document
2. Uploads it via the /ingest/upload endpoint
3. Checks chunk count via /memory/chunks
4. Queries it with multiple different queries
5. Reports results
"""
import sys, io, os, json, requests, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

BASE_URL = "http://localhost:8001"
NOTEBOOK_ID = "test-notebook-rag-001"
SESSION_ID  = "test-session-001"
USER_ID     = "test-user-001"

SEP = "=" * 65

def section(title):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)

# ----------------------------------------------------------------
# Create a test document with rich, queryable content
# ----------------------------------------------------------------
TEST_DOC_PATH = "test_rag_document.txt"
TEST_DOC_CONTENT = """\
ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING - STUDY GUIDE
============================================================

Chapter 1: Introduction to Machine Learning

Machine learning (ML) is a subset of artificial intelligence that enables
systems to learn and improve from experience without being explicitly programmed.
It focuses on developing algorithms that can access data and use it to learn for themselves.

The three main types of machine learning are:
1. Supervised Learning: The algorithm is trained on labeled data. Examples include
   linear regression, decision trees, and neural networks.
2. Unsupervised Learning: The algorithm finds patterns in unlabeled data. Examples
   include k-means clustering and principal component analysis (PCA).
3. Reinforcement Learning: An agent learns by interacting with an environment and
   receiving rewards or penalties.

Chapter 2: Neural Networks and Deep Learning

Deep learning is a type of machine learning that uses neural networks with many
layers (hence "deep"). Key concepts include:

- Neurons: Basic computational units that receive inputs, apply a weight, and
  produce an output via an activation function.
- Layers: Input layer, hidden layers, and output layer.
- Backpropagation: The algorithm used to train neural networks by adjusting weights
  to minimize the loss function.
- Activation Functions: ReLU (Rectified Linear Unit), Sigmoid, and Tanh are
  commonly used activation functions.

Famous deep learning architectures:
- Convolutional Neural Networks (CNNs): Best for image recognition tasks.
- Recurrent Neural Networks (RNNs): Best for sequential data like text.
- Transformers: The basis for large language models (LLMs) like GPT and BERT.

Chapter 3: Large Language Models (LLMs)

Large Language Models are trained on massive amounts of text data and can
generate human-like text. Key facts:
- GPT-4 was released by OpenAI in 2023 and supports multimodal inputs.
- BERT (Bidirectional Encoder Representations from Transformers) was created by Google.
- The attention mechanism allows models to focus on relevant parts of the input.
- Fine-tuning adapts a pre-trained model to a specific task with fewer data.
- RAG (Retrieval Augmented Generation) combines LLMs with external knowledge.

Chapter 4: Applications of AI

AI is being applied across many industries:
- Healthcare: Medical image analysis, drug discovery, patient diagnosis.
- Finance: Fraud detection, algorithmic trading, credit scoring.
- Transportation: Self-driving cars, traffic optimization, route planning.
- Natural Language Processing: Chatbots, translation, sentiment analysis.
- Computer Vision: Object detection, facial recognition, quality control.

Chapter 5: Ethics and Challenges

Key ethical considerations in AI:
- Bias: AI systems can inherit biases present in training data.
- Privacy: Large models memorize training data which may include personal info.
- Explainability: Many models are "black boxes" and hard to interpret.
- Job displacement: Automation may replace certain types of jobs.
- Hallucination: LLMs sometimes generate plausible-sounding but false information.

The annual global AI market is projected to reach $1.8 trillion by 2030.
As of 2024, Python is the most popular programming language for AI development.
"""

# Write test document to disk
with open(TEST_DOC_PATH, "w", encoding="utf-8") as f:
    f.write(TEST_DOC_CONTENT)
print(f"[TEST] Created test document: {TEST_DOC_PATH} ({len(TEST_DOC_CONTENT)} chars)")

# ----------------------------------------------------------------
# STEP 1: Health check
# ----------------------------------------------------------------
section("STEP 1: Health Check")
r = requests.get(f"{BASE_URL}/health", timeout=5)
print(f"  Status: {r.status_code}")
print(f"  Response: {r.json()}")
assert r.status_code == 200, "Server not healthy!"

# ----------------------------------------------------------------
# STEP 2: Upload document
# ----------------------------------------------------------------
section("STEP 2: Upload Document")
with open(TEST_DOC_PATH, "rb") as f:
    resp = requests.post(
        f"{BASE_URL}/ingest/upload",
        files={"file": ("test_rag_document.txt", f, "text/plain")},
        data={
            "user_id": USER_ID,
            "notebook_id": NOTEBOOK_ID,
            "session_id": SESSION_ID,
        },
        timeout=120
    )
print(f"  Status: {resp.status_code}")
try:
    result = resp.json()
    print(f"  Ingest status: {result.get('status')}")
    print(f"  File ID: {result.get('file_id')}")
    print(f"  Notebook ID: {result.get('notebook_id')}")
except Exception as e:
    print(f"  ERROR parsing response: {e}")
    print(f"  Raw: {resp.text[:500]}")

if resp.status_code != 200 or result.get("status") != "ingested":
    print("\n  UPLOAD FAILED - stopping test")
    sys.exit(1)

# Wait a moment for indexing to settle
time.sleep(2)

# ----------------------------------------------------------------
# STEP 3: Check chunk count in Redis
# ----------------------------------------------------------------
section("STEP 3: Verify Chunks Stored in Redis")
r = requests.get(f"{BASE_URL}/memory/chunks", params={"notebook_id": NOTEBOOK_ID}, timeout=10)
print(f"  Status: {r.status_code}")
try:
    chunks_info = r.json()
    count = chunks_info.get("chunk_count", 0)
    print(f"  Chunk count in Redis: {count}")
    preview = chunks_info.get("chunks_preview", [])
    if preview:
        print(f"  First chunk preview: {preview[0]['text'][:120]}...")
    else:
        print("  WARNING: No chunks in preview!")
    assert count > 0, f"Expected chunks in Redis, got {count}"
    print(f"  PASSED: {count} chunks stored successfully")
except Exception as e:
    print(f"  ERROR: {e}")

# ----------------------------------------------------------------
# STEP 4: Run multiple queries
# ----------------------------------------------------------------
QUERIES = [
    ("document", "What are the three main types of machine learning?"),
    ("document", "Explain how neural networks and backpropagation work"),
    ("document", "What is RAG and what are Large Language Models?"),
    ("document", "What are the ethical challenges of AI mentioned in the document?"),
    ("document", "What industries are applying AI according to the document?"),
    ("general",  "What is the capital of France?"),   # should NOT use RAG
]

section("STEP 4: Query Tests")

passed = 0
failed = 0

for qtype, query in QUERIES:
    print(f"\n  [{qtype.upper()}] Q: {query}")
    try:
        r = requests.post(
            f"{BASE_URL}/query/",
            json={
                "user_id": USER_ID,
                "session_id": SESSION_ID,
                "notebook_id": NOTEBOOK_ID,
                "query": query
            },
            timeout=60
        )
        if r.status_code == 200:
            data = r.json()
            result_data = data.get("result", {})
            # Try to extract the answer text
            if isinstance(result_data, dict):
                answer = result_data.get("answer", result_data.get("response", str(result_data)))
            else:
                answer = str(result_data)
            grounded = data.get("metadata", {}).get("grounded", False)
            source_count = data.get("metadata", {}).get("source_count", 0)
            print(f"  Grounded: {grounded} | Sources: {source_count}")
            print(f"  Answer: {answer[:250]}...")
            passed += 1
        else:
            print(f"  ERROR: HTTP {r.status_code}")
            print(f"  Body: {r.text[:300]}")
            failed += 1
    except Exception as e:
        print(f"  EXCEPTION: {e}")
        failed += 1

# ----------------------------------------------------------------
# SUMMARY
# ----------------------------------------------------------------
section("TEST SUMMARY")
print(f"  PASSED: {passed}/{len(QUERIES)} queries")
print(f"  FAILED: {failed}/{len(QUERIES)} queries")
if failed == 0:
    print("  ALL TESTS PASSED!")
else:
    print(f"  {failed} QUERY(IES) FAILED - check errors above")

# Cleanup test doc
os.remove(TEST_DOC_PATH)
print(f"\n  Cleaned up: {TEST_DOC_PATH}")
