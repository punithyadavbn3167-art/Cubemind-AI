# ============================================================
# CubeMind AI
# Stage 06.3 - Search Foundation Tests
# ============================================================


from simulator.cube import Cube

from solver.moves import (
    VALID_MOVES,
    inverse_sequence
)

from solver.node import SearchNode

from solver.search import (
    state_key,
    copy_cube,
    apply_move,
    apply_sequence,
    VisitedStates,
    SearchFrontier,
    generate_children
)


# ============================================================
# TEST 1 - STATE KEY
# ============================================================

def test_state_key():

    cube = Cube()

    key = state_key(cube)

    assert isinstance(
        key,
        tuple
    )

    assert len(key) == 54

    print(
        "✓ Test 1 - State key working"
    )


# ============================================================
# TEST 2 - STATE KEY UNIQUENESS
# ============================================================

def test_state_key_changes():

    cube = Cube()

    solved_key = state_key(cube)

    cube.move("R")

    moved_key = state_key(cube)

    assert solved_key != moved_key

    print(
        "✓ Test 2 - State key changes after move"
    )


# ============================================================
# TEST 3 - STATE KEY RESTORATION
# ============================================================

def test_state_key_restoration():

    cube = Cube()

    original_key = state_key(cube)

    cube.move("R")
    cube.move("R'")

    restored_key = state_key(cube)

    assert original_key == restored_key

    print(
        "✓ Test 3 - State key restored correctly"
    )


# ============================================================
# TEST 4 - COPY
# ============================================================

def test_copy_cube():

    cube = Cube()

    copied = copy_cube(cube)

    assert copied is not cube

    assert state_key(copied) == state_key(cube)

    print(
        "✓ Test 4 - Cube copying working"
    )


# ============================================================
# TEST 5 - COPY INDEPENDENCE
# ============================================================

def test_copy_independence():

    cube = Cube()

    copied = copy_cube(cube)

    copied.move("R")

    assert state_key(cube) != state_key(copied)

    assert cube.is_solved()

    assert not copied.is_solved()

    print(
        "✓ Test 5 - Cube copies are independent"
    )


# ============================================================
# TEST 6 - APPLY MOVE
# ============================================================

def test_apply_move():

    cube = Cube()

    moved = apply_move(
        cube,
        "R"
    )

    assert cube.is_solved()

    assert not moved.is_solved()

    print(
        "✓ Test 6 - Apply move working"
    )


# ============================================================
# TEST 7 - APPLY MOVE + INVERSE
# ============================================================

def test_apply_move_inverse():

    cube = Cube()

    moved = apply_move(
        cube,
        "R"
    )

    restored = apply_move(
        moved,
        "R'"
    )

    assert restored.is_solved()

    print(
        "✓ Test 7 - Move inverse restores cube"
    )


# ============================================================
# TEST 8 - APPLY SEQUENCE
# ============================================================

def test_apply_sequence():

    cube = Cube()

    moved = apply_sequence(
        cube,
        "R U F"
    )

    assert cube.is_solved()

    assert not moved.is_solved()

    print(
        "✓ Test 8 - Apply sequence working"
    )


# ============================================================
# TEST 9 - APPLY SEQUENCE + INVERSE
# ============================================================

def test_apply_sequence_inverse():

    sequence = "R U F R2 D B'"

    cube = Cube()

    moved = apply_sequence(
        cube,
        sequence
    )

    inverse = inverse_sequence(
        sequence
    )

    restored = apply_sequence(
        moved,
        " ".join(inverse)
    )

    assert restored.is_solved()

    print(
        "✓ Test 9 - Sequence inverse restores cube"
    )


# ============================================================
# TEST 10 - VISITED STATES
# ============================================================

def test_visited_states():

    cube = Cube()

    visited = VisitedStates()

    assert not visited.contains(cube)

    visited.add(cube)

    assert visited.contains(cube)

    assert visited.size() == 1

    print(
        "✓ Test 10 - Visited-state tracking working"
    )


# ============================================================
# TEST 11 - VISITED DIFFERENT STATES
# ============================================================

def test_visited_different_states():

    cube = Cube()

    visited = VisitedStates()

    visited.add(cube)

    cube.move("R")

    assert not visited.contains(cube)

    visited.add(cube)

    assert visited.size() == 2

    print(
        "✓ Test 11 - Different states tracked"
    )


# ============================================================
# TEST 12 - FRONTIER
# ============================================================

def test_frontier():

    cube = Cube()

    node = SearchNode(
        state=cube
    )

    frontier = SearchFrontier()

    assert frontier.is_empty()

    frontier.add(node)

    assert frontier.size() == 1

    removed = frontier.remove()

    assert removed is node

    assert frontier.is_empty()

    print(
        "✓ Test 12 - Search frontier working"
    )


# ============================================================
# TEST 13 - SEARCH NODE
# ============================================================

def test_search_node():

    cube = Cube()

    root = SearchNode(
        state=cube
    )

    child_cube = apply_move(
        cube,
        "R"
    )

    child = root.create_child(
        state=child_cube,
        move="R"
    )

    assert child.parent is root

    assert child.move == "R"

    assert child.depth == 1

    assert child.get_path() == ["R"]

    print(
        "✓ Test 13 - Search node working"
    )


# ============================================================
# TEST 14 - SEARCH NODE PATH
# ============================================================

def test_search_node_path():

    cube = Cube()

    root = SearchNode(
        state=cube
    )

    cube_r = apply_move(
        cube,
        "R"
    )

    node_r = root.create_child(
        state=cube_r,
        move="R"
    )

    cube_ru = apply_move(
        cube_r,
        "U"
    )

    node_ru = node_r.create_child(
        state=cube_ru,
        move="U"
    )

    cube_ruff = apply_move(
        cube_ru,
        "F"
    )

    node_ruff = node_ru.create_child(
        state=cube_ruff,
        move="F"
    )

    assert node_ruff.get_path() == [
        "R",
        "U",
        "F"
    ]

    assert node_ruff.get_path_string() == (
        "R U F"
    )

    assert node_ruff.depth == 3

    print(
        "✓ Test 14 - Search path tracking working"
    )


# ============================================================
# TEST 15 - GENERATE CHILDREN
# ============================================================

def test_generate_children():

    cube = Cube()

    root = SearchNode(
        state=cube
    )

    children = generate_children(
        root
    )

    assert len(children) == 18

    for child in children:

        assert child.parent is root

        assert child.depth == 1

        assert child.move in VALID_MOVES

        assert not child.state.is_solved()

    print(
        "✓ Test 15 - 18 child states generated"
    )


# ============================================================
# TEST 16 - CHILD STATES UNIQUE
# ============================================================

def test_child_states_unique():

    cube = Cube()

    root = SearchNode(
        state=cube
    )

    children = generate_children(
        root
    )

    keys = [
        state_key(child.state)
        for child in children
    ]

    assert len(keys) == len(
        set(keys)
    )

    print(
        "✓ Test 16 - Child states are unique"
    )


# ============================================================
# TEST 17 - CUSTOM MOVES
# ============================================================

def test_custom_moves():

    cube = Cube()

    root = SearchNode(
        state=cube
    )

    children = generate_children(
        root,
        allowed_moves=[
            "R",
            "U",
            "F"
        ]
    )

    assert len(children) == 3

    assert children[0].move == "R"
    assert children[1].move == "U"
    assert children[2].move == "F"

    print(
        "✓ Test 17 - Custom move generation working"
    )


# ============================================================
# TEST 18 - INVALID TYPES
# ============================================================

def test_invalid_types():

    try:
        state_key("not a cube")
        assert False
    except TypeError:
        pass

    try:
        copy_cube("not a cube")
        assert False
    except TypeError:
        pass

    try:
        apply_move(
            "not a cube",
            "R"
        )
        assert False
    except TypeError:
        pass

    try:
        apply_sequence(
            "not a cube",
            "R U"
        )
        assert False
    except TypeError:
        pass

    try:
        SearchFrontier().add(
            "not a node"
        )
        assert False
    except TypeError:
        pass

    print(
        "✓ Test 18 - Type validation working"
    )


# ============================================================
# TEST 19 - RANDOM SEQUENCES
# ============================================================

def test_random_sequences():

    import random

    for _ in range(50):

        length = random.randint(
            1,
            20
        )

        sequence = random.choices(
            VALID_MOVES,
            k=length
        )

        sequence = " ".join(
            sequence
        )

        cube = Cube()

        moved = apply_sequence(
            cube,
            sequence
        )

        inverse = inverse_sequence(
            sequence
        )

        restored = apply_sequence(
            moved,
            " ".join(inverse)
        )

        assert restored.is_solved()

    print(
        "✓ Test 19 - 50 random sequences passed"
    )


# ============================================================
# RUN TESTS
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("CUBEMIND AI - STAGE 06.3")
    print("SEARCH FOUNDATION TEST")
    print("=" * 60)

    test_state_key()
    test_state_key_changes()
    test_state_key_restoration()

    test_copy_cube()
    test_copy_independence()

    test_apply_move()
    test_apply_move_inverse()

    test_apply_sequence()
    test_apply_sequence_inverse()

    test_visited_states()
    test_visited_different_states()

    test_frontier()

    test_search_node()
    test_search_node_path()

    test_generate_children()
    test_child_states_unique()
    test_custom_moves()

    test_invalid_types()

    test_random_sequences()

    print()
    print("=" * 60)
    print("✓ ALL SEARCH FOUNDATION TESTS PASSED")
    print("STAGE 06.3: VALID")
    print("=" * 60)