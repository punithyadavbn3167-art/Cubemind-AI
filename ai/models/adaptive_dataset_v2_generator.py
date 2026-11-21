
    original_feature_names = [
        "misplaced_stickers",
        "correct_stickers",
        "front_misplaced",
        "right_misplaced",
        "back_misplaced",
        "left_misplaced",
        "up_misplaced",
        "down_misplaced",
        "max_face_misplaced",
        "mean_face_misplaced",
        "std_face_misplaced",
    ]

    report = {
        "project": "CubeMind AI",
        "experiment": "Adaptive solver selection - feature set V2",
        "original_model_features": len(original_feature_names),
        "additional_features": len(NEW_FEATURE_NAMES),
        "total_model_features": (
            len(original_feature_names)
            + len(NEW_FEATURE_NAMES)
        ),
        "total_csv_columns": len(output_columns),
        "samples": len(new_rows),
        "new_features": NEW_FEATURE_NAMES,
        "state_reconstruction_verified": True,
        "original_dataset_preserved": True,
        "class_distribution": {
            "batch_faster": sum(
                row["batch_faster"].lower() == "true"
                for row in new_rows
            ),
            "batch_slower_or_equal": sum(
                row["batch_faster"].lower() == "false"
                for row in new_rows
            ),
        },
        "feature_ranges": {},
    }
