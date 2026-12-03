from mathShortcuts import finalText


def test_fraction():
    assert finalText("//frac", ["a", "b"]) == "(a)/(b)"


def test_power_uses_superscripts():
    assert finalText("//pow", ["x", "2"]) == "x²"
    assert finalText("//pow", ["x", "2y+1"]) == "x²ʸ⁺¹"
    assert finalText("//pow", ["x", "Q"]) == "x^(Q)"


def test_integral_limits():
    assert finalText("//int", ["0", "1"]) == "∫₀¹"
    assert finalText("//iint", ["", ""]) == "∬"


def test_subscript():
    assert finalText("//_", ["12"]) == "₁₂"
