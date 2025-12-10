from app.schemas import OperationType

def compute_result(operand1: float, operand2: float, operation: OperationType) -> float:
    if operation == "add":
        return operand1 + operand2
    if operation == "sub":
        return operand1 - operand2
    if operation == "mul":
        return operand1 * operand2
    if operation == "div":
        if operand2 == 0:
            raise ValueError("Division by zero is not allowed")
        return operand1 / operand2
    if operation == "pow":
        return operand1 ** operand2
    if operation == "mod":
        if operand2 == 0:
            raise ValueError("Modulo by zero is not allowed")
        return operand1 % operand2

    raise ValueError(f"Unsupported operation {operation}")