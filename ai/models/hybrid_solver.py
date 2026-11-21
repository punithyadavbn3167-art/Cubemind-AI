
from pathlib import Path

from simulator.cube import Cube
from solver.moves import VALID_MOVES
from solver.search import copy_cube
from solver.heuristic import stronger_heuristic

from ai.models.mlp_predictor import CubeMLPPredictor


PROJECT_ROOT = Path(__file__).resolve().parents[2]

EXPANDED_MODEL = PROJECT_ROOT / "data/ml/models/expanded_mlp.pth"
EXPANDED_SCALER = PROJECT_ROOT / "data/ml/models/expanded_mlp_scaler.joblib"


def state_to_key(state):
    """Convert a cube state into a 54-character string."""

    return "".join(
        sticker
        for face in ("front", "right", "back", "left", "up", "down")
        for sticker in state[face]
    )


class HybridIDAStarSolver:

    def __init__(self, max_depth=10, batch_inference=True):

        self.max_depth = max_depth
        self.batch_inference = batch_inference

        self.predictor = CubeMLPPredictor(
            model_path=EXPANDED_MODEL,
            scaler_path=EXPANDED_SCALER
        )

        self.nodes_expanded = 0
        self.solution = []

        self.prediction_cache = {}

        self.prediction_calls = 0
        self.prediction_batches = 0

        self._current_path = []

    # --------------------------------------------------
    # SINGLE STATE PREDICTION
    # --------------------------------------------------

    def predict_distance(self, cube):

        key = state_to_key(cube.get_state())

        if key not in self.prediction_cache:

            prediction = self.predictor.predict(key)

            self.prediction_cache[key] = prediction[
                "estimated_distance"
            ]

            self.prediction_calls += 1

            if not self.batch_inference:
                self.prediction_batches += 1

        return self.prediction_cache[key]

    # --------------------------------------------------
    # SUCCESSOR GENERATION AND ML RANKING
    # --------------------------------------------------

    def rank_successors(self, cube, previous_move):

        successors = []
        uncached_states = {}

        for move in VALID_MOVES:

            # Avoid consecutive moves on the same face.
            if previous_move is not None:

                if (
                    len(self._current_path) >= 2
                    and self._current_path[-2][0] == previous_move[0]
                    and move[0] == previous_move[0]
                ):
                    continue

            child = copy_cube(cube)
            child.move(move)

            key = state_to_key(child.get_state())

            successors.append((key, move, child))

            if key not in self.prediction_cache:
                uncached_states[key] = key

        if uncached_states:

            state_keys = list(uncached_states.keys())

            if self.batch_inference:

                # BATCH MODE
                # Predict several successor states together.

                predictions = self.predictor.predict_many(
                    state_keys
                )

                for key, prediction in zip(
                    state_keys,
                    predictions
                ):

                    self.prediction_cache[key] = prediction[
                        "estimated_distance"
                    ]

                self.prediction_calls += len(state_keys)
                self.prediction_batches += 1

            else:

                # SINGLE MODE
                # Predict each successor independently.

                for key in state_keys:

                    prediction = self.predictor.predict(key)

                    self.prediction_cache[key] = prediction[
                        "estimated_distance"
                    ]

                    self.prediction_calls += 1
                    self.prediction_batches += 1

        ranked = [
            (
                self.prediction_cache[key],
                move,
                child
            )
            for key, move, child in successors
        ]

        # Explore lower predicted distance first.
        ranked.sort(key=lambda item: item[0])

        return ranked

    # --------------------------------------------------
    # IDA* SOLVER
    # --------------------------------------------------

    def solve(self, cube):

        self.nodes_expanded = 0
        self.solution = []

        self.prediction_cache = {}

        self.prediction_calls = 0
        self.prediction_batches = 0

        self._current_path = []

        if cube.is_solved():

            return {
                "solved": True,
                "moves": [],
                "nodes_expanded": 0
            }

        # Classical heuristic controls IDA* thresholds.
        # ML is never used for pruning.

        threshold = stronger_heuristic(cube)

        while threshold <= self.max_depth:

            self._current_path = []

            result = self._search(
                cube=copy_cube(cube),
                g=0,
                threshold=threshold,
                previous_move=None
            )

            if result is True:

                return {
                    "solved": True,
                    "moves": self.solution.copy(),
                    "nodes_expanded": self.nodes_expanded
                }

            if result == float("inf"):
                break

            threshold = result

        return {
            "solved": False,
            "moves": [],
            "nodes_expanded": self.nodes_expanded
        }

    # --------------------------------------------------
    # RECURSIVE IDA* SEARCH
    # --------------------------------------------------

    def _search(self, cube, g, threshold, previous_move):

        self.nodes_expanded += 1

        if cube.is_solved():

            self.solution = self._current_path.copy()

            return True

        # Admissible classical heuristic.
        h = stronger_heuristic(cube)

        f = g + h

        if f > threshold:
            return f

        if g >= self.max_depth:
            return float("inf")

        minimum = float("inf")

        # ML only changes successor exploration order.
        successors = self.rank_successors(
            cube,
            previous_move
        )

        for prediction, move, child in successors:

            self._current_path.append(move)

            result = self._search(
                cube=child,
                g=g + 1,
                threshold=threshold,
                previous_move=move
            )

            self._current_path.pop()

            if result is True:
                return True

            minimum = min(minimum, result)

        return minimum


# --------------------------------------------------
# INDEPENDENT SOLUTION VERIFICATION
# --------------------------------------------------

def verify_solution(original_cube, moves):

    verification_cube = copy_cube(original_cube)

    for move in moves:
        verification_cube.move(move)

    return verification_cube.is_solved()


# --------------------------------------------------
# MAIN TEST
# --------------------------------------------------

if __name__ == "__main__":

    print("CUBEMIND AI - HYBRID IDA*")
    print("=" * 55)

    cube = Cube()
    cube.execute_sequence("R U F")

    print("Initial cube solved:", cube.is_solved())

    # True  = batch inference
    # False = single inference

    solver = HybridIDAStarSolver(
        max_depth=10,
        batch_inference=True
    )

    result = solver.solve(cube)

    print("\nSOLVER RESULT")
    print("-" * 40)

    print("Solved:", result["solved"])
    print("Solution:", result["moves"])
    print("Nodes expanded:", result["nodes_expanded"])

    print("\nML STATISTICS")
    print("-" * 40)

    print("ML prediction calls:", solver.prediction_calls)
    print("Prediction batches:", solver.prediction_batches)

    print(
        "Unique cached states:",
        len(solver.prediction_cache)
    )

    print(
        "Inference mode:",
        "BATCH" if solver.batch_inference else "SINGLE"
    )

    print("\nINDEPENDENT VERIFICATION")
    print("-" * 40)

    if result["solved"]:

        verified = verify_solution(
            cube,
            result["moves"]
        )

    else:
        verified = False

    print("Verified:", verified)
