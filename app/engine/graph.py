from typing import Dict, Any, List
from datetime import datetime
from app.engine.node import NODE_REGISTRY, call_node

class Engine:
    def __init__(self, graph_spec: Dict[str, Any]):
        self.graph = graph_spec
        self.node_map = {n['name']: n for n in graph_spec.get('nodes', [])}
        self.edges = graph_spec.get('edges', {})
        self.log: List[Dict[str, Any]] = []

    def run(self, initial_state: Dict[str, Any], max_iters: int = 200):
        state = dict(initial_state or {})
        entry = self.graph.get('entry')
        if not entry:
            nodes = list(self.node_map.keys())
            if not nodes:
                raise ValueError('Graph has no nodes.')
            entry = nodes[0]

        to_run = [entry]
        iterations = 0
        self.log = []

        while to_run:
            if iterations >= max_iters:
                self.log.append({
                    'timestamp': datetime.utcnow().isoformat() + 'Z',
                    'event': 'max_iterations_reached',
                    'iterations': iterations
                })
                break

            node_name = to_run.pop(0)
            node_spec = self.node_map.get(node_name)
            if node_spec is None:
                self.log.append({'timestamp': datetime.utcnow().isoformat() + 'Z', 'event': 'missing_node', 'node': node_name})
                continue

            func_name = node_spec.get('func_name')
            fn = NODE_REGISTRY.get(func_name)
            if fn is None:
                self.log.append({'timestamp': datetime.utcnow().isoformat() + 'Z', 'event': 'unregistered_function', 'node': node_name, 'func_name': func_name})
                continue

            input_snapshot = state.copy()
            try:
                delta = call_node(fn, state) or {}
            except Exception as e:
                self.log.append({'timestamp': datetime.utcnow().isoformat() + 'Z', 'event': 'node_error', 'node': node_name, 'func_name': func_name, 'error': str(e)})
                iterations += 1
                continue

            state.update(delta)
            self.log.append({'timestamp': datetime.utcnow().isoformat() + 'Z', 'node': node_name, 'func': func_name, 'input': input_snapshot, 'delta': delta, 'state_after': state.copy()})

            next_nodes = self.edges.get(node_name, [])
            to_run = list(next_nodes) + to_run
            iterations += 1

        return state, self.log
