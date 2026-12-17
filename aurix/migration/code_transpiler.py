"""Automated Code Transpiler and Framework Migrator for Milestone 31.

Performs semantic code modernization, framework translation (e.g., Flask -> FastAPI,
CommonJS -> ESM, Python 2 -> Python 3), and syntax invariant preservation.
"""

import ast
from dataclasses import dataclass, field
import re
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class TransformationStep:
    name: str
    description: str
    occurrences: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "occurrences": self.occurrences,
        }


@dataclass
class TranspilationResult:
    source_language: str
    target_language: str
    original_code: str
    transformed_code: str
    transformations: List[TransformationStep] = field(default_factory=list)
    syntax_valid: bool = True
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_language": self.source_language,
            "target_language": self.target_language,
            "original_code": self.original_code,
            "transformed_code": self.transformed_code,
            "transformations_count": sum(t.occurrences for t in self.transformations),
            "transformations": [t.to_dict() for t in self.transformations],
            "syntax_valid": self.syntax_valid,
            "error_message": self.error_message,
            "original_loc": len(self.original_code.splitlines()),
            "transformed_loc": len(self.transformed_code.splitlines()),
        }


class CodeTranspiler:
    """Modernizes legacy source code through rule-based AST and regex rewriting pipelines."""

    def __init__(self) -> None:
        pass

    def modernize_python(self, source_code: str) -> TranspilationResult:
        """Modernizes legacy Python 2 idioms, deprecated standard libs, and raw SQL queries to modern Python 3.10+."""
        code = source_code
        applied: List[TransformationStep] = []

        # 1. Convert Python 2 print statements: print "foo" -> print("foo")
        print_pat = re.compile(r"^(\s*)print\s+(?!\()(.+)$", re.MULTILINE)
        matches = print_pat.findall(code)
        if matches:
            code = print_pat.sub(r"\1print(\2)", code)
            applied.append(
                TransformationStep(
                    name="python2_print_modernization",
                    description="Converted legacy print statement to print() function call.",
                    occurrences=len(matches),
                )
            )

        # 2. Convert xrange -> range
        if "xrange(" in code:
            cnt = len(re.findall(r"\bxrange\s*\(", code))
            code = re.sub(r"\bxrange\s*\(", "range(", code)
            applied.append(
                TransformationStep(
                    name="xrange_to_range",
                    description="Replaced deprecated xrange() with modern range().",
                    occurrences=cnt,
                )
            )

        # 3. Convert dict.has_key(k) -> k in dict
        has_key_pat = re.compile(r'([a-zA-Z0-9_]+)\.has_key\(\s*["\']?([a-zA-Z0-9_]+)["\']?\s*\)')
        matches = has_key_pat.findall(code)
        if matches:
            code = has_key_pat.sub(r"'\2' in \1", code)
            applied.append(
                TransformationStep(
                    name="has_key_to_in_operator",
                    description="Converted dict.has_key() to Python 'in' operator.",
                    occurrences=len(matches),
                )
            )

        # 4. Convert unicode(x) -> str(x)
        if "unicode(" in code:
            cnt = len(re.findall(r"\bunicode\s*\(", code))
            code = re.sub(r"\bunicode\s*\(", "str(", code)
            applied.append(
                TransformationStep(
                    name="unicode_to_str",
                    description="Replaced obsolete unicode() constructor with str().",
                    occurrences=cnt,
                )
            )

        # 5. Convert except Exception, e: -> except Exception as e:
        except_pat = re.compile(r"except\s+([a-zA-Z0-9_]+)\s*,\s*([a-zA-Z0-9_]+)\s*:")
        matches = except_pat.findall(code)
        if matches:
            code = except_pat.sub(r"except \1 as \2:", code)
            applied.append(
                TransformationStep(
                    name="except_comma_to_as",
                    description="Converted 'except Exc, var:' syntax to 'except Exc as var:'.",
                    occurrences=len(matches),
                )
            )

        # 6. urllib2 imports -> httpx/urllib.request
        if "import urllib2" in code or "from urllib2 import" in code:
            code = re.sub(r"import\s+urllib2", "import urllib.request as urllib2", code)
            code = re.sub(r"from\s+urllib2\s+import\s+urlopen", "from urllib.request import urlopen", code)
            applied.append(
                TransformationStep(
                    name="urllib2_to_modern_urllib",
                    description="Migrated deprecated urllib2 imports to urllib.request standard library.",
                    occurrences=1,
                )
            )

        # 7. Secure SQL execution strings: cursor.execute("SELECT ... %s" % x) -> parameterized query
        raw_sql_pat = re.compile(
            r'cursor\.execute\(\s*(["\']SELECT\s+.*WHERE\s+([a-zA-Z0-9_]+)\s*=\s*)%s(["\']\s*%\s*([a-zA-Z0-9_]+))\s*\)',
            re.IGNORECASE,
        )
        if raw_sql_pat.search(code):
            code = raw_sql_pat.sub(r'cursor.execute(\1?\3, (\4,))', code)
            # Remove the trailing % var inside the string
            code = re.sub(r'["\']\s*%\s*([a-zA-Z0-9_]+)\)', r'", (\1,))', code)
            applied.append(
                TransformationStep(
                    name="parameterize_raw_sql",
                    description="Replaced unsafe string formatting in SQL execute() with parameterized binding.",
                    occurrences=1,
                )
            )

        # Syntax verification
        syntax_valid = True
        err_msg = None
        try:
            ast.parse(code)
        except SyntaxError as e:
            syntax_valid = False
            err_msg = f"SyntaxError in transformed code at line {e.lineno}: {e.msg}"

        return TranspilationResult(
            source_language="python2",
            target_language="python3",
            original_code=source_code,
            transformed_code=code,
            transformations=applied,
            syntax_valid=syntax_valid,
            error_message=err_msg,
        )

    def migrate_flask_to_fastapi(self, flask_code: str) -> TranspilationResult:
        """Migrates synchronous Flask web service to asynchronous FastAPI with type annotations."""
        code = flask_code
        applied: List[TransformationStep] = []

        # 1. Imports
        if "from flask import" in code or "import flask" in code:
            code = re.sub(
                r"from\s+flask\s+import\s+Flask,\s*jsonify,\s*request",
                "from fastapi import FastAPI, Request\nfrom fastapi.responses import JSONResponse",
                code,
            )
            code = re.sub(
                r"from\s+flask\s+import\s+Flask,\s*jsonify",
                "from fastapi import FastAPI\nfrom fastapi.responses import JSONResponse",
                code,
            )
            code = re.sub(r"from\s+flask\s+import\s+Flask", "from fastapi import FastAPI", code)
            applied.append(
                TransformationStep(
                    name="flask_to_fastapi_imports",
                    description="Replaced Flask imports with FastAPI and JSONResponse.",
                    occurrences=1,
                )
            )

        # 2. Application instantiation: app = Flask(__name__) -> app = FastAPI(title="MigratedService")
        flask_inst_pat = re.compile(r"app\s*=\s*Flask\(__name__\)")
        if flask_inst_pat.search(code):
            code = flask_inst_pat.sub('app = FastAPI(title="ModernizedAPI", version="2.0.0")', code)
            applied.append(
                TransformationStep(
                    name="app_instantiation",
                    description="Migrated Flask(__name__) to FastAPI application instance.",
                    occurrences=1,
                )
            )

        # 3. Route decorators: @app.route('/path', methods=['GET']) -> @app.get('/path')
        get_route_pat = re.compile(r"@app\.route\(\s*(['\"][^'\"]+['\"])\s*,\s*methods=\s*\[\s*['\"]GET['\"]\s*\]\s*\)")
        get_matches = get_route_pat.findall(code)
        if get_matches:
            code = get_route_pat.sub(r"@app.get(\1)", code)
            applied.append(
                TransformationStep(
                    name="route_get_mapping",
                    description="Converted @app.route(..., methods=['GET']) to @app.get(...).",
                    occurrences=len(get_matches),
                )
            )

        post_route_pat = re.compile(r"@app\.route\(\s*(['\"][^'\"]+['\"])\s*,\s*methods=\s*\[\s*['\"]POST['\"]\s*\]\s*\)")
        post_matches = post_route_pat.findall(code)
        if post_matches:
            code = post_route_pat.sub(r"@app.post(\1)", code)
            applied.append(
                TransformationStep(
                    name="route_post_mapping",
                    description="Converted @app.route(..., methods=['POST']) to @app.post(...).",
                    occurrences=len(post_matches),
                )
            )

        # Default route without methods to @app.get
        simple_route_pat = re.compile(r"@app\.route\(\s*(['\"][^'\"]+['\"])\s*\)")
        simple_matches = simple_route_pat.findall(code)
        if simple_matches:
            code = simple_route_pat.sub(r"@app.get(\1)", code)
            applied.append(
                TransformationStep(
                    name="route_default_get_mapping",
                    description="Converted default @app.route(...) to @app.get(...).",
                    occurrences=len(simple_matches),
                )
            )

        # 4. Convert def endpoint(...) to async def endpoint(...)
        def_pat = re.compile(r"^(\s*)def\s+([a-zA-Z0-9_]+)\s*\((.*)\)\s*:", re.MULTILINE)
        def_matches = def_pat.findall(code)
        if def_matches:
            code = def_pat.sub(r"\1async def \2(\3):", code)
            applied.append(
                TransformationStep(
                    name="async_handler_conversion",
                    description="Upgraded synchronous endpoint handlers to native asynchronous coroutines.",
                    occurrences=len(def_matches),
                )
            )

        # 5. Convert return jsonify(...) to return ...
        jsonify_pat = re.compile(r"return\s+jsonify\((.*)\)")
        jsonify_matches = jsonify_pat.findall(code)
        if jsonify_matches:
            code = jsonify_pat.sub(r"return \1", code)
            applied.append(
                TransformationStep(
                    name="jsonify_to_native_dict",
                    description="Simplified return jsonify(dict) to native dictionary return.",
                    occurrences=len(jsonify_matches),
                )
            )

        # Syntax check
        syntax_valid = True
        err_msg = None
        try:
            ast.parse(code)
        except SyntaxError as e:
            syntax_valid = False
            err_msg = f"SyntaxError in transformed FastAPI code at line {e.lineno}: {e.msg}"

        return TranspilationResult(
            source_language="flask",
            target_language="fastapi",
            original_code=flask_code,
            transformed_code=code,
            transformations=applied,
            syntax_valid=syntax_valid,
            error_message=err_msg,
        )

    def modernize_javascript(self, js_code: str) -> TranspilationResult:
        """Modernizes CommonJS and ES5 JavaScript to modern ES2022+ standards."""
        code = js_code
        applied: List[TransformationStep] = []

        # 1. var -> const/let
        var_pat = re.compile(r"^\s*var\s+([a-zA-Z0-9_$]+)\s*=", re.MULTILINE)
        var_matches = var_pat.findall(code)
        if var_matches:
            code = var_pat.sub(r"const \1 =", code)
            applied.append(
                TransformationStep(
                    name="var_to_const",
                    description="Replaced function-scoped 'var' with immutable 'const' declarations.",
                    occurrences=len(var_matches),
                )
            )

        # 2. require('pkg') -> import pkg from 'pkg'
        req_pat = re.compile(r"(?:const|let|var)\s+([a-zA-Z0-9_$]+)\s*=\s*require\(\s*['\"]([^'\"]+)['\"]\s*\);?")
        req_matches = req_pat.findall(code)
        if req_matches:
            code = req_pat.sub(r"import \1 from '\2';", code)
            applied.append(
                TransformationStep(
                    name="commonjs_to_esm",
                    description="Transpiled CommonJS require() calls to standard ES module imports.",
                    occurrences=len(req_matches),
                )
            )

        # 3. module.exports = ... -> export default ...
        mod_exp_pat = re.compile(r"module\.exports\s*=\s*([a-zA-Z0-9_$]+);?")
        if mod_exp_pat.search(code):
            code = mod_exp_pat.sub(r"export default \1;", code)
            applied.append(
                TransformationStep(
                    name="export_default_modernization",
                    description="Converted module.exports assignment to ES6 export default.",
                    occurrences=1,
                )
            )

        return TranspilationResult(
            source_language="commonjs_es5",
            target_language="esm_es2022",
            original_code=js_code,
            transformed_code=code,
            transformations=applied,
            syntax_valid=True,
        )
