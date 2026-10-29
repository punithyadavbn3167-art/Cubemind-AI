# ============================================================
# CubeMind AI
# Stage 06.10 - Solver Performance Tests
# ============================================================

from solver.performance import (
    benchmark_scramble,
    benchmark_scrambles,
    summarize_results,
    benchmark_random
)


# ============================================================
# TEST 1
# SINGLE SCRAMBLE BENCHMARK
# ============================================================

def test_single_benchmark():

    result = benchmark_scramble(
        "R U F",
        max_depth=7
    )

    assert isinstance(
        result,
        dict
    )

    assert result["solved"]

    assert result["solution_valid"]

    assert result["input_unchanged"]

    assert (
        result["time_seconds"]
        >= 0
    )

    assert (
        result["nodes_expanded"]
        > 0
    )

    assert (
        result["move_count"]
        > 0
    )

    print(
        "✓ Test 1 - Single benchmark passed"
    )


# ============================================================
# TEST 2
# MULTIPLE SCRAMBLES
# ============================================================

def test_multiple_benchmarks():

    scrambles = [
        "R",
        "U F",
        "R U F",
        "L D B",
        "R F U L"
    ]

    results = benchmark_scrambles(
        scrambles,
        max_depth=8
    )

    assert len(
        results
    ) == len(scrambles)

    for result in results:

        assert result["solved"]

        assert result["solution_valid"]

        assert result["input_unchanged"]

    print(
        "✓ Test 2 - Multiple benchmarks passed"
    )


# ============================================================
# TEST 3
# SUMMARY
# ============================================================

def test_summary():

    scrambles = [
        "R",
        "U",
        "F",
        "R U",
        "R U F"
    ]

    results = benchmark_scrambles(
        scrambles,
        max_depth=7
    )

    summary = summarize_results(
        results
    )

    assert (
        summary["total_tests"]
        == 5
    )

    assert (
        summary["solved"]
        == 5
    )

    assert (
        summary["failed"]
        == 0
    )

    assert (
        summary["success_rate"]
        == 1.0
    )

    assert (
        summary["average_time"]
        >= 0
    )

    assert (
        summary["average_nodes"]
        > 0
    )

    assert (
        summary["average_solution_length"]
        > 0
    )

    print(
        "✓ Test 3 - Summary statistics passed"
    )


# ============================================================
# TEST 4
# RANDOM BENCHMARK
# ============================================================

def test_random_benchmark():

    results = benchmark_random(
        count=10,
        scramble_length=5,
        max_depth=10
    )

    assert len(
        results
    ) == 10

    for result in results:

        assert result["solved"]

        assert result["solution_valid"]

        assert result["input_unchanged"]

        assert (
            result["time_seconds"]
            >= 0
        )

        assert (
            result["nodes_expanded"]
            > 0
        )

    print(
        "✓ Test 4 - Random benchmark passed"
    )


# ============================================================
# TEST 5
# RANDOM BENCHMARK SUMMARY
# ============================================================

def test_random_summary():

    results = benchmark_random(
        count=10,
        scramble_length=5,
        max_depth=10
    )

    summary = summarize_results(
        results
    )

    assert (
        summary["total_tests"]
        == 10
    )

    assert (
        summary["solved"]
        == 10
    )

    assert (
        summary["success_rate"]
        == 1.0
    )

    assert (
        summary["maximum_time"]
        >= summary["minimum_time"]
    )

    assert (
        summary["maximum_nodes"]
        >= summary["minimum_nodes"]
    )

    assert (
        summary["maximum_solution_length"]
        >= summary["minimum_solution_length"]
    )

    print(
        "✓ Test 5 - Random summary passed"
    )


# ============================================================
# TEST 6
# PERFORMANCE DATA CONSISTENCY
# ============================================================

def test_data_consistency():

    result = benchmark_scramble(
        "R U F L",
        max_depth=8
    )

    assert result["solved"]

    assert result["solution_valid"]

    assert result["input_unchanged"]

    assert isinstance(
        result["scramble"],
        str
    )

    assert isinstance(
        result["solution"],
        str
    )

    assert isinstance(
        result["move_count"],
        int
    )

    assert isinstance(
        result["nodes_expanded"],
        int
    )

    assert isinstance(
        result["time_seconds"],
        float
    )

    print(
        "✓ Test 6 - Performance data consistency passed"
    )


# ============================================================
# TEST 7
# DIFFERENT SCRAMBLE LENGTHS
# ============================================================

def test_length_performance():

    lengths = [
        1,
        2,
        3,
        4,
        5
    ]

    for length in lengths:

        results = benchmark_random(
            count=3,
            scramble_length=length,
            max_depth=8
        )

        assert len(
            results
        ) == 3

        for result in results:

            assert result["solved"]

            assert result["solution_valid"]

    print(
        "✓ Test 7 - Different scramble lengths passed"
    )


# ============================================================
# TEST 8
# INPUT VALIDATION
# ============================================================

def test_input_validation():

    try:

        benchmark_scrambles(
            "R U F"
        )

        assert False

    except TypeError:

        pass

    try:

        benchmark_random(
            count=0
        )

        assert False

    except ValueError:

        pass

    try:

        benchmark_random(
            count=5,
            scramble_length=0
        )

        assert False

    except ValueError:

        pass

    try:

        summarize_results(
            []
        )

        assert False

    except ValueError:

        pass

    print(
        "✓ Test 8 - Input validation passed"
    )


# ============================================================
# MAIN BENCHMARK
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.10"
    )

    print(
        "SOLVER PERFORMANCE BENCHMARK"
    )

    print("=" * 60)

    print()

    # --------------------------------------------------------
    # BASIC TESTS
    # --------------------------------------------------------

    test_single_benchmark()

    test_multiple_benchmarks()

    test_summary()

    test_random_benchmark()

    test_random_summary()

    test_data_consistency()

    test_length_performance()

    test_input_validation()

    # --------------------------------------------------------
    # PERFORMANCE REPORT
    # --------------------------------------------------------

    print()

    print(
        "=" * 60
    )

    print(
        "PERFORMANCE BENCHMARK"
    )

    print(
        "=" * 60
    )

    print()

    scrambles = [
        "R",
        "R U",
        "R U F",
        "R U F L",
        "R U F L B",
        "R U F L B D"
    ]

    results = benchmark_scrambles(
        scrambles,
        max_depth=10
    )

    for index, result in enumerate(
        results,
        start=1
    ):

        from solver.performance import print_result

        print_result(
            result,
            index=index
        )

    summary = summarize_results(
        results
    )

    from solver.performance import print_summary

    print_summary(
        summary
    )

    # --------------------------------------------------------
    # RANDOM PERFORMANCE
    # --------------------------------------------------------

    print()

    print(
        "=" * 60
    )

    print(
        "RANDOM 5-MOVE PERFORMANCE"
    )

    print(
        "=" * 60
    )

    random_results = benchmark_random(
        count=20,
        scramble_length=5,
        max_depth=10
    )

    for index, result in enumerate(
        random_results,
        start=1
    ):

        print_result(
            result,
            index=index
        )

    random_summary = summarize_results(
        random_results
    )

    print_summary(
        random_summary
    )

    # --------------------------------------------------------
    # FINAL VALIDATION
    # --------------------------------------------------------

    assert (
        summary["success_rate"]
        == 1.0
    )

    assert (
        random_summary["success_rate"]
        == 1.0
    )

    print()

    print("=" * 60)

    print(
        "✓ ALL PERFORMANCE TESTS PASSED"
    )

    print(
        "STAGE 06.10: VALID"
    )

    print("=" * 60)