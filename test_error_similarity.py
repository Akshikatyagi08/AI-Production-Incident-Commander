
from agents.incident_memory import calculate_error_similarity


# Test 1: Same words, different order
similarity1 = calculate_error_similarity(
    "database connection failed",
    "connection database failed"
)

print("Test 1 Similarity:", similarity1)
assert similarity1 == 1.0


# Test 2: Partially similar errors
similarity2 = calculate_error_similarity(
    "database connection failed",
    "database connection timeout"
)

print("Test 2 Similarity:", similarity2)
assert similarity2 == 0.5


# Test 3: Completely different errors
similarity3 = calculate_error_similarity(
    "database connection failed",
    "frontend css broken"
)

print("Test 3 Similarity:", similarity3)
assert similarity3 == 0.0


# Test 4: Punctuation and uppercase
similarity4 = calculate_error_similarity(
    "DATABASE-CONNECTION FAILED!",
    "database connection failed"
)

print("Test 4 Similarity:", similarity4)
assert similarity4 == 1.0


# Test 5: Empty error
similarity5 = calculate_error_similarity(
    "",
    "database connection failed"
)

print("Test 5 Similarity:", similarity5)
assert similarity5 == 0


print("\nAll similarity tests passed!")
