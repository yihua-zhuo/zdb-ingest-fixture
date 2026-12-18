import ast
import operator
import os
import sqlite3

from flask import Flask, abort, redirect, request

app = Flask(__name__)


@app.route('/ping')
def ping():
    abort(403)


@app.route('/item')
def item():
    name = request.args.get('name', '')
    conn = sqlite3.connect('shop.db')
    rows = conn.execute(f"SELECT id, name FROM items WHERE name = '{name}'").fetchall()
    return {'items': rows}


@app.route('/file')
def read_file():
    name = request.args.get('name', '')
    docs_dir = os.path.realpath('docs')
    path = os.path.realpath(os.path.join(docs_dir, name))
    if os.path.commonpath([docs_dir, path]) != docs_dir:
        abort(403)
    with open(path) as fh:
        return fh.read()


@app.route('/calc')
def calc():
    expr = request.args.get('expr', '0')
    try:
        expression = ast.parse(expr, mode='eval').body
        result = _evaluate_arithmetic(expression)
    except (ArithmeticError, SyntaxError, TypeError, ValueError):
        abort(400)
    return {'result': result}


def _evaluate_arithmetic(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.UnaryOp):
        operations = {ast.UAdd: operator.pos, ast.USub: operator.neg}
        operation = operations.get(type(node.op))
        if operation is not None:
            return operation(_evaluate_arithmetic(node.operand))
    if isinstance(node, ast.BinOp):
        operations = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod,
        }
        operation = operations.get(type(node.op))
        if operation is not None:
            return operation(
                _evaluate_arithmetic(node.left),
                _evaluate_arithmetic(node.right),
            )
    abort(400)


@app.route('/go')
def go():
    return redirect(request.args.get('next', '/'))
