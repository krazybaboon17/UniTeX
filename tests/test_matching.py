import matching


def step(engine, word, now=0.0):
    return engine.step(word, now)


def test_simple_shortcut_replaced():
    a = step(matching.Engine(), "//pi")
    assert a.kind == "replace" and a.erase == "//pi" and a.insert == "π" and a.keep == ""


def test_text_typed_after_shortcut_is_kept():
    a = step(matching.Engine(), "x = //theta ")
    assert a.erase == "//theta " and a.insert == "θ " and a.keep == " "


def test_no_match_for_plain_text():
    assert step(matching.Engine(), "hello world") is None


def test_ambiguous_shortcut_waits_then_expands():
    e = matching.Engine()
    assert e.step("//inf", 0.0) is None          # could still become //infty
    assert e.wake_in(0.0) == matching.PENDING_DELAY
    assert e.step("//inf", 0.1) is None          # not long enough yet
    a = e.step("//inf", 0.0 + matching.PENDING_DELAY)
    assert a.kind == "replace" and a.insert == "∞"


def test_longer_shortcut_wins_when_typed_fully():
    a = step(matching.Engine(), "//infty")
    assert a.insert == "∞" and a.erase == "//infty"


def test_template_detected():
    a = step(matching.Engine(), "//frac")
    assert a.kind == "template" and a.name == "//frac" and a.prefix == ""


def test_pow_keeps_base_as_prefix():
    a = step(matching.Engine(), "x//pow")
    assert a.kind == "template" and a.name == "//pow" and a.prefix == "x" and a.erase == "//pow"


def test_url_is_not_expanded():
    assert step(matching.Engine(), "https://pi") is None
    assert step(matching.Engine(), "see http://example.com//pi") is None


def test_shortcut_after_url_still_works():
    a = step(matching.Engine(), "see https://x.com //pi")
    assert a is not None and a.insert == "π"


def test_cheatsheet_trigger():
    a = step(matching.Engine(), "notes //?")
    assert a.kind == "cheatsheet" and a.erase == "//?"


def test_single_letter_number_sets():
    e = matching.Engine()
    assert e.step("//R", 0.0) is None            # prefix of //Rightarrow
    assert e.step("//R", 1.0).insert == "ℝ"
    assert step(matching.Engine(), "//Rightarrow").insert == "⇒"
    for key, sym in (("//N", "ℕ"), ("//Q", "ℚ"), ("//C", "ℂ")):
        assert step(matching.Engine(), key).insert == sym
