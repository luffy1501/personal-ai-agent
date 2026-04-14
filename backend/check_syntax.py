import ast

files = [
    'app/memory/chunk_store.py',
    'app/services/ingest_service.py',
    'agent/retrieval/retriever.py',
    'agent/retrieval/rag_tool.py',
    'app/api/memory.py',
    'app/services/planner.py',
]

all_ok = True
for f in files:
    try:
        with open(f, encoding='utf-8') as fh:
            source = fh.read()
        ast.parse(source)
        print(f'OK  {f}')
    except SyntaxError as e:
        print(f'SYNTAX ERROR in {f}: {e}')
        all_ok = False
    except Exception as e:
        print(f'ERROR reading {f}: {e}')
        all_ok = False

if all_ok:
    print('\nAll files parse OK - no syntax errors')
else:
    print('\nSome files have errors!')
    raise SystemExit(1)
