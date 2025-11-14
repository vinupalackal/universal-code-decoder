
import ast, re
from typing import Dict

def _analyze_python(code:str)->Dict:
    try:
        tree=ast.parse(code)
    except Exception as e:
        return {"error":str(e)}
    funcs=sum(isinstance(n,ast.FunctionDef) for n in ast.walk(tree))
    classes=sum(isinstance(n,ast.ClassDef) for n in ast.walk(tree))
    imports=sum(isinstance(n,(ast.Import,ast.ImportFrom)) for n in ast.walk(tree))
    lines=len([l for l in code.splitlines() if l.strip()])
    return {"num_functions":funcs,"num_classes":classes,"num_imports":imports,"num_lines":lines}

def analyze_code_structure(code:str, language:str="python")->Dict:
    if language=="python":
        return _analyze_python(code)
    lines=len([l for l in code.splitlines() if l.strip()])
    return {"num_lines":lines}
