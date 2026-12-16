from flask import Flask, render_template, request, jsonify
import mysql.connector
import ast
import operator

app = Flask(__name__)

# MySQL connection
import os
import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("UDAY_ROOT"),
        database=os.environ.get("DB_NAME", "calculators_db")
    )

# Safe mathematical calculation
operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv
}

def calculate_expression(expression):

    if len(expression) > 255:
        raise ValueError("Expression is too long")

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

    if isinstance(result, bool) or not isinstance(result, (int, float)):
        raise ValueError("Invalid result")

    if not __import__("math").isfinite(result):
        raise ValueError("Invalid result")

    return result


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/calculate", methods=["POST"])
def calculate():

    try:
        data = request.get_json()
        expression = data.get("expression", "").strip()

        if not expression:
            return jsonify({"error": "Enter a calculation"}), 400

        result = calculate_expression(expression)

        # Connect to MySQL
        db = get_db_connection()
        cursor = db.cursor()

        sql = """
        INSERT INTO calculate (expression, result)
        VALUES (%s, %s)
        """

        cursor.execute(sql, (expression, str(result)))
        db.commit()

        cursor.close()
        db.close()

        return jsonify({"result": str(result)})

    except ZeroDivisionError:
        return jsonify({"error": "Cannot divide by zero"}), 400

    except Exception:
        return jsonify({"error": "Invalid calculation or database connection error"}), 400


@app.route("/history")
def history():

    try:
        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute(
            "SELECT * FROM calculate ORDER BY id DESC"
        )

        records = cursor.fetchall()

        cursor.close()
        db.close()

        return render_template(
            "history.html",
            records=records
        )

    except Exception:
        return "Database connection error"


if __name__ == "__main__":
    app.run(debug=True)