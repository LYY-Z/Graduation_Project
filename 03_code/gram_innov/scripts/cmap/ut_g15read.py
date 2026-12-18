"""Unit test for g15_read.n90_reading (12-13 21:10 rule): synthetic points, no data files needed."""
import re
src = open("g15_read.py", encoding="utf-8").read()
fn = src[src.index("def n90_reading"):src.index("\n\n\nR = {}")]
exec(fn)
def P(all_, en, nen, nne, nt=10, valid=True):
    return dict(i_all=dict(closure_sum_ratio=all_), i_enough=dict(closure_sum_ratio=en, n=nen), v=dict(n_not_enough=nne, n_teachers=nt), positive_valid=valid)
I = dict(status="incomplete")
cases = [("1500 pos, 3000 ok", P(.8, .5, 4, 6), P(.75, .5, 4, 6), "装得进"),
         ("1500 pos, 3000 < .7", P(.8, .5, 4, 6), P(.65, .5, 4, 6), "不稳定"),
         ("1500 pos but (iv)", P(.8, .5, 4, 6, valid=False), I, "肯定性读数不成立（(iv) 代价或被老师拖累）"),
         ("1500 not, enough majority, enough .3", P(.5, .3, 8, 2), I, "被稀释（够量老师上）"),
         ("1500 not, ne > half, 3000 pending", P(.5, .3, 3, 7), I, "pending (+1500 未达标且不够量过半，改读第 3000 轮)"),
         ("1500 not, 3000 pos", P(.5, .3, 3, 7), P(.72, .3, 3, 7), "装得进"),
         ("1500 not, 3000 not, still ne", P(.5, .3, 3, 7), P(.6, .3, 3, 7), "读不出"),
         ("1500 not, 3000 not, enough now", P(.5, .3, 3, 7), P(.6, .35, 7, 3), "被稀释（够量老师上）"),
         ("1500 not, no enough teacher but not half", P(.5, None, 0, 0, nt=0), I, "读不出（无够量老师）")]
ok = True
for n, a, b, exp in cases:
    r = n90_reading(a, b)["reading"]; c = r == exp; ok &= c; print("PASS" if c else "FAIL", n, "->", r)
print("ALL PASS" if ok else "SOME FAIL")
