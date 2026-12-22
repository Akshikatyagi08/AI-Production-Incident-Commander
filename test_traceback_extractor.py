
from agents.log_analyzer import read_logs, extract_tracebacks

logs = read_logs()

tracebacks = extract_tracebacks(logs)

print("\n========== EXTRACTED TRACEBACKS ==========\n")

for index, traceback in enumerate(tracebacks, start=1):
    print(f"\n--- Traceback {index} ---")
    print(traceback)

print("\nTotal tracebacks extracted:", len(tracebacks))

assert len(tracebacks) == 3, "Expected exactly 3 tracebacks!"

print("\nTEST PASSED!")
