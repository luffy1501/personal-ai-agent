import json
from typing import Dict, Optional
from datetime import datetime
from app.models.memory_models import NotebookMeta, ResearchState
from app.memory.redis_manager import get_redis_client

r = get_redis_client()

NOTEBOOK_KEY = "notebook:{notebook_id}"


def create_notebook(notebook_id: str, name: str, description: str = "", tags=None):
    notebook = NotebookMeta(
        notebook_id=notebook_id,
        name=name,
        description=description,
        created_at=datetime.utcnow(),
        tags=tags or [],
        research_state=ResearchState()
    )
    
    key = NOTEBOOK_KEY.format(notebook_id=notebook_id)
    r.set(key, notebook.model_dump_json())
    return notebook


def get_notebook(notebook_id: str) -> Optional[NotebookMeta]:
    key = NOTEBOOK_KEY.format(notebook_id=notebook_id)
    data = r.get(key)
    if not data:
        return None
    return NotebookMeta.model_validate_json(data)


def update_research_state(notebook_id: str, state_updates: Dict):
    """
    Merge new insights into existing research state.
    state_updates: dict with keys 'facts', 'insights', etc.
    """
    nb = get_notebook(notebook_id)
    if not nb:
        return

    current = nb.research_state
    
    # Simple list extensions (can be improved with deduplication later)
    if "facts" in state_updates:
        current.facts.extend(state_updates["facts"])
        # Deduplicate
        current.facts = list(set(current.facts))
        
    if "insights" in state_updates:
        current.insights.extend(state_updates["insights"])
        current.insights = list(set(current.insights))
        
    if "open_questions" in state_updates:
        current.open_questions.extend(state_updates["open_questions"])
        current.open_questions = list(set(current.open_questions))
        
    if "next_steps" in state_updates:
        current.next_steps = state_updates["next_steps"]  # Replace mostly? Or extend? Let's extend for now.
        current.next_steps = list(set(current.next_steps))

    current.last_updated = datetime.utcnow()
    nb.research_state = current
    
    key = NOTEBOOK_KEY.format(notebook_id=notebook_id)
    r.set(key, nb.model_dump_json())
    print(f"[NOTEBOOK_STORE] Updated research state for {notebook_id}")


def list_notebooks():
    # SCAN for keys (simplified for now)
    keys = r.keys("notebook:*")
    notebooks = []
    for k in keys:
        data = r.get(k)
        if data:
            notebooks.append(NotebookMeta.model_validate_json(data))
    return notebooks
