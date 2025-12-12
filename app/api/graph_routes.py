from fastapi import APIRouter, HTTPException
from uuid import uuid4
from app.models import GraphCreateRequest, GraphCreateResponse, GraphRunRequest
from typing import Dict, Any
from app.engine.graph import Engine

router = APIRouter()
GRAPHS: Dict[str, Dict] = {}
RUNS: Dict[str, Dict] = {}

# ensure sample workflows register nodes
try:
    from app.workflows import code_review  # noqa: F401
except Exception:
    pass

@router.post('/graph/create', response_model=GraphCreateResponse)
def create_graph(req: GraphCreateRequest):
    graph_id = uuid4().hex
    GRAPHS[graph_id] = req.dict()
    return {'graph_id': graph_id}

@router.post('/graph/run')
def run_graph(req: GraphRunRequest):
    graph = GRAPHS.get(req.graph_id)
    if not graph:
        raise HTTPException(status_code=404, detail='Graph not found')
    engine = Engine(graph)
    final_state, log = engine.run(req.initial_state)
    run_id = uuid4().hex
    RUNS[run_id] = {'graph_id': req.graph_id, 'state': final_state, 'log': log}
    return {'run_id': run_id, 'final_state': final_state, 'log': log}

@router.get('/graph/state/{run_id}')
def get_run_state(run_id: str):
    run = RUNS.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail='Run not found')
    return run
