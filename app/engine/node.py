from typing import Callable, Dict, Any
import inspect

NODE_REGISTRY: Dict[str, Callable] = {}

def register_node(name: str):
    def decorator(fn: Callable):
        NODE_REGISTRY[name] = fn
        return fn
    return decorator

def call_node(fn, state: Dict[str, Any]):
    if inspect.iscoroutinefunction(fn):
        import asyncio
        return asyncio.run(fn(state) or {})
    res = fn(state) or {}
    if not isinstance(res, dict):
        raise TypeError('Node functions must return a dict.')
    return res
