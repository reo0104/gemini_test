from algorithms import (
    binary_search,
    bracket_stack,
    bubble_sort,
    fizzbuzz,
    recursion_factorial,
)

REGISTRY = {
    "fizzbuzz": fizzbuzz,
    "bubble_sort": bubble_sort,
    "binary_search": binary_search,
    "recursion_factorial": recursion_factorial,
    "bracket_stack": bracket_stack,
}

ORDERED_IDS = [
    "fizzbuzz",
    "bubble_sort",
    "binary_search",
    "recursion_factorial",
    "bracket_stack",
]
