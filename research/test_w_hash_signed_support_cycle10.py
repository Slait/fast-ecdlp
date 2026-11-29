#!/usr/bin/env python3
"""Small-field regression for the sign-closed W-HASH support polynomial.

The factor-base rule is h(y) < Y0 OR h(-y) < Y0, together with a
rational cube lift x^3 = y^2 - 7. A one-sided P(h(y)) support test is wrong.
"""
P = 163
Y0 = 30
COEFFS = [
    35, 149, 14, 85, 89, 76, 23, 43, 79, 0, 52, 25,
    60, 87, 161, 96, 67, 18, 148, 131, 146, 159, 6, 18,
    51, 101, 83, 51, 47, 16, 55, 51, 88, 23, 66, 150,
    79, 70, 144, 33, 17, 159, 70, 114, 137, 82, 32, 72,
]
Y = 53

def h(x):
    out = 0
    for c in reversed(COEFFS):
        out = (out * x + c) % P
    return out

def falling_hash(t):
    out = 1
    for j in range(Y0):
        out = out * (t - j) % P
    return out

def main():
    d = (Y * Y - 7) % P
    t_plus = h(Y)
    t_minus = h((-Y) % P)
    cube_test = pow(d, (P - 1) // 3, P)

    assert d == 31
    assert cube_test == 1
    assert t_plus == 76 and t_minus == 25
    assert not (0 <= t_plus < Y0)
    assert 0 <= t_minus < Y0

    one_sided = falling_hash(t_plus)
    sign_closed = falling_hash(t_plus) * falling_hash(t_minus) % P
    assert one_sided == 29
    assert falling_hash(t_minus) == 0
    assert sign_closed == 0

    print({
        "p": P,
        "Y0": Y0,
        "y": Y,
        "d=y^2-7": d,
        "cube_test": cube_test,
        "h(y)": t_plus,
        "h(-y)": t_minus,
        "P(h(y))": one_sided,
        "P(h(-y))": falling_hash(t_minus),
        "P(h(y))*P(h(-y))": sign_closed,
        "one_sided_support_rejects_valid_signed_root": True,
        "sign_closed_support_accepts": True,
    })

if __name__ == "__main__":
    main()
