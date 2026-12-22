use frame_counts::writes;

fn whole_frame(width: u32, height: u32, batch: u32) -> u32 {
    width.checked_mul(height).unwrap().div_ceil(batch)
}

#[test]
fn a_divisible_width_hides_the_incorrect_whole_frame_formula() {
    assert_eq!(writes(64, 8, 32), Some(16));
    assert_eq!(whole_frame(64, 8, 32), 16);
}

#[test]
fn a_partial_batch_belongs_to_each_row() {
    assert_eq!(writes(65, 8, 32), Some(24));
    assert_eq!(whole_frame(65, 8, 32), 17);
}

#[test]
fn empty_and_invalid_do_not_share_a_result() {
    assert_eq!(writes(0, 8, 32), Some(0));
    assert_eq!(writes(65, 8, 0), None);
}
