from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class NodeSpec(BaseModel):
    name: str
    func_name: str
    params: Optional[Dict[str, Any]] = None

class GraphCreateRequest(BaseModel):
    nodes: List[NodeSpec]
    edges: Dict[str, List[str]]
    entry: Optional[str] = None

class GraphCreateResponse(BaseModel):
    graph_id: str

class GraphRunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any] = {}
