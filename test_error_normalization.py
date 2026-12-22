from agents.incident_memory import normalize_error_text


# Test 1: Uppercase
result1 = normalize_error_text(
    "DATABASE CONNECTION FAILED"
)

assert result1 == "database connection failed"


# Test 2: Punctuation
result2 = normalize_error_text(
    "Database Connection Failed!"
)

assert result2 == "database connection failed"


# Test 3: Extra spaces
result3 = normalize_error_text(
    "  Database   Connection   Failed  "
)

assert result3 == "database connection failed"


# Test 4: Mixed format
result4 = normalize_error_text(
    "DATABASE-Connection: FAILED!!!"
)

assert result4 == "database connection failed"


print("All error normalization tests passed!")