
from flask import Flask, render_template, request, jsonify
import mysql.connector
import ast
import operator
import math
import os

app = Flask(__name__)


# DATABASE CONNECTION
def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", "UDAY_ROOT"),
        database=os.environ.get("DB_NAME", "my_calculator_project"),
        port=int(os.environ.get("DB_PORT", "3306"))
    )


# SAFE OPERATORS
operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv
}


# CALCULATION FUNCTION
def calculate_expression(expression):

    if len(expression) > 255:
        raise ValueError("Expression too long")

    tree = ast.parse(expression, mode="eval")

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Invalid operator")

            left = evaluate(node.left)
            right = evaluate(node.right)

            return operators[op_type](left, right)

        if isinstance(node, ast.UnaryOp):
            value = evaluate(node.operand)

            if isinstance(node.op, ast.UAdd):
                return value

            if isinstance(node.op, ast.USub):
                return -value

        raise ValueError("Invalid expression")

    result = evaluate(tree)

    if isinstance(result, bool):
        raise ValueError("Invalid result")

    if not isinstance(result, (int, float)):
        raise ValueError("Invalid result")

    if not math.isfinite(result):
        raise ValueError("Invalid result")

    return result


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# CALCULATE
@app.route("/calculate", methods=["POST"])
def calculate():

    db = None
    cursor = None

    try:
        data = request.get_json(silent=True) or {}
        expression = data.get("expression", "")

        if not isinstance(expression, str):
            return jsonify({"error": "Invalid expression"}), 400

        expression = expression.strip()

        if not expression:
            return jsonify({"error": "Enter a calculation"}), 400

        result = calculate_expression(expression)

        db = get_db_connection()
        cursor = db.cursor()

        sql = """
            INSERT INTO calculate (expression, result)
            VALUES (%s, %s)
        """

        cursor.execute(sql, (expression, str(result)))
        db.commit()

        return jsonify({"result": str(result)})

    except ZeroDivisionError:
        return jsonify({"error": "Cannot divide by zero"}), 400

    except Exception as e:
        print("Calculation Error:", e)
        return jsonify({
            "error": "Calculation or database error"
        }), 400

    finally:
        if cursor:
            cursor.close()

        if db and db.is_connected():
            db.close()


# HISTORY PAGE
@app.route("/history")
def history():

    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute("""
            SELECT id, expression, result, created_at
            FROM calculate
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

        return render_template(
            "history.html",
            records=records
        )

    except Exception as e:
        print("History Error:", e)
        return "Database connection error. Check your MySQL settings."

    finally:
        if cursor:
            cursor.close()

        if db and db.is_connected():
            db.close()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=True
    )
