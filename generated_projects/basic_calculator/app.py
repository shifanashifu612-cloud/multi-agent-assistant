'''app.py
"""Entry point for the Basic Calculator Flask application.

This module creates a Flask app, serves the main UI template, and provides a
simple JSON API endpoint used by the front‑end JavaScript to perform arithmetic
operations.

The UI (``templates/index.html``) is expected to send a POST request to the
``/calculate`` endpoint with a JSON payload containing:

* ``num1`` – first numeric operand (int or float)
* ``num2`` – second numeric operand (int or float)
* ``op``   – operation identifier, one of ``"add"``, ``"sub"``, ``"mul"`` or
  ``"div"``

The endpoint returns a JSON response with either ``{"result": <value>}`` on
success or ``{"error": "<message>"}`` when the request is malformed or a
division‑by‑zero is attempted.
"""

from __future__ import annotations

from flask import Flask, jsonify, render_template, request
from typing import Callable, Dict, Tuple

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Helper functions for arithmetic operations
# ---------------------------------------------------------------------------

def _add(a: float, b: float) -> float:
    """Return the sum of *a* and *b*."""
    return a + b


def _sub(a: float, b: float) -> float:
    """Return the difference *a* - *b*."""
    return a - b


def _mul(a: float, b: float) -> float:
    """Return the product of *a* and *b*."""
    return a * b


def _div(a: float, b: float) -> float:
    """Return the quotient *a* / *b*.

    Raises:
        ZeroDivisionError: If *b* is zero.
    """
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return a / b

# Mapping from operation identifier to the corresponding callable
_OPERATIONS: Dict[str, Callable[[float, float], float]] = {
    "add": _add,
    "sub": _sub,
    "mul": _mul,
    "div": _div,
}

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route('/')
def index() -> str:
    """Render the main calculator page.

    Returns:
        The rendered ``index.html`` template.
    """
    return render_template('index.html')


@app.route('/calculate', methods=['POST'])
def calculate() -> Tuple[Dict[str, float] | Dict[str, str], int]:
    """Perform the requested arithmetic operation.

    Expects a JSON payload with ``num1``, ``num2`` and ``op`` fields.  The
    response is a JSON object containing either ``result`` or ``error``.

    Returns:
        A tuple ``(payload, status_code)`` suitable for Flask's ``jsonify``.
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify(error="Invalid JSON payload"), 400

    # Extract and validate operands
    try:
        num1 = float(data.get('num1'))
        num2 = float(data.get('num2'))
    except (TypeError, ValueError):
        return jsonify(error="Both 'num1' and 'num2' must be numeric"), 400

    # Validate operation
    op = data.get('op')
    if op not in _OPERATIONS:
        return jsonify(error="Invalid operation. Use 'add', 'sub', 'mul' or 'div'"), 400

    # Perform calculation with graceful error handling for division by zero
    try:
        result = _OPERATIONS[op](num1, num2)
    except ZeroDivisionError as exc:
        return jsonify(error=str(exc)), 400

    return jsonify(result=result), 200


# ---------------------------------------------------------------------------
# Application entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    # Enable debug mode for development; this can be toggled via an
    # environment variable or a command‑line flag in a more sophisticated
    # deployment scenario.
    app.run(host='0.0.0.0', port=5000, debug=True)
'''