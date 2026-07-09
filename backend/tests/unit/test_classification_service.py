from app.services.classification_service import determine_review_status, CONFIDENCE_THRESHOLD


def test_high_confidence_both_scores_auto_approves():
    assert determine_review_status(0.9, 0.9) == "auto_approved"


def test_low_extraction_confidence_forces_review():
    assert determine_review_status(0.5, 0.95) == "needs_review"


def test_low_classification_confidence_forces_review():
    assert determine_review_status(0.95, 0.5) == "needs_review"


def test_exact_threshold_value_auto_approves():
    # Boundary is inclusive on the pass side: confidence == threshold auto-
    # approves (the check is `< threshold`, not `<= threshold`). Pinned
    # explicitly so a future refactor can't silently flip the comparison and
    # change auto-approval behavior in production without a test failing.
    assert determine_review_status(CONFIDENCE_THRESHOLD, 0.99) == "auto_approved"


def test_just_below_threshold_forces_review():
    assert determine_review_status(CONFIDENCE_THRESHOLD - 0.001, 0.99) == "needs_review"


def test_just_above_threshold_auto_approves():
    assert determine_review_status(CONFIDENCE_THRESHOLD + 0.01, CONFIDENCE_THRESHOLD + 0.01) == "auto_approved"
