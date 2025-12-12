import ast
from typing import List
from app.engine.node import register_node
from app.engine.tools import register_tool

@register_tool('count_lines')
def count_lines(code: str):
    return len(code.splitlines())

def _extract_function_sources(source: str) -> List[str]:
    try:
        module = ast.parse(source)
    except SyntaxError:
        return [source]

    funcs = []
    for node in module.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = node.lineno - 1
            end = getattr(node, 'end_lineno', None)
            if end is None:
                if node.body:
                    end = node.body[-1].lineno
                else:
                    end = node.lineno
            lines = source.splitlines()
            start = max(0, start)
            end = min(len(lines), end)
            func_src = '\n'.join(lines[start:end])
            funcs.append(func_src + ('' if func_src.endswith('\n') else '\n'))
    if not funcs:
        return [source]
    return funcs

@register_node('extract_functions')
def extract_functions(state: dict):
    code = state.get('code', '') or ''
    funcs = _extract_function_sources(code)
    return {'functions': funcs, 'num_functions': len(funcs)}

@register_node('check_complexity')
def check_complexity(state: dict):
    funcs = state.get('functions', [])
    scores = [len(f.splitlines()) for f in funcs]
    return {'complexity': scores}

@register_node('detect_issues')
def detect_issues(state: dict):
    issues = []
    for i, c in enumerate(state.get('complexity', [])):
        if c > 20:
            issues.append({'function_index': i, 'reason': 'too long'})
    return {'issues': issues, 'num_issues': len(issues)}

@register_node('suggest_improvements')
def suggest_improvements(state: dict):
    if state.get('issues'):
        return {'suggestions': ['Refactor large functions']}
    return {'suggestions': ['Looks good']}
