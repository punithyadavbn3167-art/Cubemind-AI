# ============================================================
# CubeMind AI
# STEP 03 - Cube State Test
# ============================================================

from config.settings import SCAN_NUMBER
from cube_state.converter import load_cube_set


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("CubeMind AI - STEP 03")
    print("Cube State Test")
    print("=" * 60)

    print()

    # --------------------------------------------------------
    # CURRENT SCAN NUMBER
    # --------------------------------------------------------

    print(
        f"Scanner Number: {SCAN_NUMBER:02d}"
    )

    print()

    # --------------------------------------------------------
    # LOAD CURRENT CUBE SCAN
    # --------------------------------------------------------

    cube = load_cube_set()

    # --------------------------------------------------------
    # PRINT CUBE STATE
    # --------------------------------------------------------

    cube.print_state()

    print()
    print("=" * 60)

    # --------------------------------------------------------
    # CHECK TOTAL STICKERS
    # --------------------------------------------------------

    total_stickers = len(
        cube.all_stickers()
    )

    print(
        f"Total stickers: "
        f"{total_stickers}/54"
    )

    # --------------------------------------------------------
    # TEST RESULT
    # --------------------------------------------------------

    if total_stickers == 54:

        print()
        print("TEST PASSED")
        print("54 stickers detected.")

    else:

        print()
        print("TEST FAILED")

        print(
            f"Expected: 54"
        )

        print(
            f"Detected: {total_stickers}"
        )


# ============================================================
# PROGRAM ENTRY
# ============================================================

if __name__ == "__main__":

    main()