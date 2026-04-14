
import uvicorn
import os
import sys
import traceback

# Ensure backend dir is in path
sys.path.append(os.getcwd())

if __name__ == "__main__":
    print("Starting server...")
    try:
        # Configure logging to file? 
        # Easier: just run execution in try-except block at top level of imported app?
        # But uvicorn imports the app string.
        
        # We will try to run via uvicorn.run
        uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=False, log_level="debug")
    except Exception:
        with open("server_error.log", "w") as f:
            f.write(traceback.format_exc())
            
