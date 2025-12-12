from typing import Callable, Dict, Any

TOOLS: Dict[str, Callable] = {}

def register_tool(name: str):
    def decorator(fn: Callable):
        TOOLS[name] = fn
        return fn
    return decorator

def get_tool(name: str):
    return TOOLS.get(name)
