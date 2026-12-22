// Compile with --extern frame_counts pointing to the pinned upstream library.
use frame_counts::writes;

#[test]
fn fixed_task_counts_match_at_both_batch_sizes() {
    assert_eq!(writes(64, 8, 32), Some(16));
    assert_eq!(writes(64, 8, 8), Some(64));
    assert_eq!((32 * 2, 8 * 2), (64, 16));
}

#[test]
fn invalid_batch_and_empty_image_have_distinct_results() {
    assert_eq!(writes(64, 8, 0), None);
    assert_eq!(writes(0, 8, 32), Some(0));
}
