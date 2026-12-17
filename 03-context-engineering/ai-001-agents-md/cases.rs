// verify.sh extracts this function from the pinned MoteMQ source.
include!("topic.rs");

#[test]
fn ascii_limit() {
    assert!(valid_topic_name(&"a".repeat(512)));
    assert!(!valid_topic_name(&"a".repeat(513)));
}

#[test]
fn utf8_limit() {
    let exact = "屏".repeat(170) + "aa";
    let over = "屏".repeat(171);
    assert_eq!((exact.chars().count(), exact.len()), (172, 512));
    assert_eq!((over.chars().count(), over.len()), (171, 513));
    assert!(valid_topic_name(&exact));
    assert!(!valid_topic_name(&over));
    assert!(!valid_topic_name(&(exact + "a")));
}

#[test]
fn empty_name() {
    assert!(!valid_topic_name(""));
}

#[test]
fn reserved_characters() {
    for name in ["room/+/temp", "room/#", "a\0b"] {
        assert!(!valid_topic_name(name));
    }
}

#[test]
fn ordinary_name() {
    assert!(valid_topic_name("room/温度"));
}
