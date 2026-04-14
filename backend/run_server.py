
import uvicorn
import os
import sys
import io

# Force UTF-8 for stdout/stderr on Windows.
# errors='replace' ensures any stray emoji in ANY library
# can NEVER crash the process - they just print as '?' characters.
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


# Ensure backend dir is in path
sys.path.append(os.getcwd())

if __name__ == "__main__":
    print("Starting server...")
    try:
        uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=True, log_level="info")
    except Exception as e:
        import traceback
        traceback.print_exc()
