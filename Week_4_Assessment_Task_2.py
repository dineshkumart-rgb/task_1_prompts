needle = "Secret code is BLUE-749."
filler = ("Support ticket processing note. " * 250).strip()
long_context = f"{filler} {needle} {filler}"

assert needle in long_context
extracted = "BLUE-749" if "BLUE-749" in long_context else "NOT_FOUND"

arithmetic_expr = (125 * 4) + (360 // 3) - 85
assert arithmetic_expr == 535

print("Context check:", extracted)
print("Arithmetic check:", arithmetic_expr)