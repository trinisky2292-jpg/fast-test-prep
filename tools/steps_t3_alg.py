"""Worked answers for the algebra lessons of Topic 3: 3-4 words to expressions (by hand),
3-6 distributive property and factoring, 3-7 simplifying (by program)."""
import re
from fractions import Fraction
from math import gcd

from steps_t3_common import (
    alg_tokens, back_check, combine, eval_expr, factors, fmt, join_list, pick_value, render, run,
    same_expr, subst, term_str, terms_str, letters,
)


def ct(q):
    return q["choices"][q["correctAnswer"]]


# ===================================================================== 3-4 (written by hand, checked by program)
VERB = {"+": "adds", "-": "subtracts", "*": "multiplies", "/": "divides"}


def sub_check(ans, var, fit):
    """'Try n = 4: n + 8 = 4 + 8 = 12, and 12 is ...' built by the engine."""
    val = pick_value(ans, var, positive=True)
    toks = subst(alg_tokens(ans), {var: val})
    v, acts = run(toks)
    return f"Try {var} = {val}: {ans} = {render(toks)} = {fmt(v)}, and {fit(val, int(v))}."


def one_op(key, meaning, var, num, op, order, fit, orderdesc=None):
    if op == "+":
        ans = f"{var} + {num}"
    elif op == "*":
        ans = f"{num}{var}"
    elif op == "-":
        ans = f"{var} - {num}" if order == "vn" else f"{num} - {var}"
    else:
        ans = f"{var} ÷ {num}" if order == "vn" else f"{num} ÷ {var}"
    s2 = orderdesc or f"The letter {var} stands for the number, and the other number is {num}."
    steps = [f"'{key}' means {meaning}.", s2, f"So the expression is {ans}."]
    forms = {("+", "vn"): f"{var} + {num}", ("-", "vn"): f"{var} - {num}", ("-", "nv"): f"{num} - {var}",
             ("*", "vn"): f"{num}{var}", ("/", "vn"): f"{var} ÷ {num}", ("/", "nv"): f"{num} ÷ {var}"}
    cands = []
    for (op2, ord2), e in forms.items():
        if same_expr(e, ans):
            continue
        if op2 == op:
            if op in "-/":
                cands.append((e, f"{e} has the numbers the wrong way round: {(orderdesc or ans + ' is the right order').rstrip('.')}."))
        else:
            cands.append((e, f"{e} {VERB[op2]}, but '{key}' means {meaning}."))
    return dict(ans=ans, var=var, steps=steps, fit=fit, cands=cands)


T34 = {}


def reg(qn, **kw):
    T34[f"3-4-q{qn}"] = kw


def reg_one(qn, *a, **k):
    T34[f"3-4-q{qn}"] = one_op(*a, **k)


reg_one(1, "increased by", "add", "n", 8, "+", "vn", lambda v, r: f"{r} is {v} increased by 8")
reg_one(2, "the product of", "multiply", "x", 6, "*", "vn", lambda v, r: f"{r} is the product of 6 and {v}")
reg_one(3, "less than", "take away", "y", 4, "-", "vn", lambda v, r: f"{r} is 4 less than {v}",
        orderdesc="'4 less than y' means start with y and take 4 away, so y comes first: y - 4.")
reg_one(4, "divided by", "divide", "m", 3, "/", "vn", lambda v, r: f"{r} is {v} divided by 3")
reg_one(5, "the sum of", "add", "p", 12, "+", "vn", lambda v, r: f"{r} is the sum of {v} and 12")
reg_one(6, "twice", "multiply by 2", "x", 2, "*", "vn", lambda v, r: f"{r} is twice {v}")
reg_one(11, "decreased by", "subtract", "x", 9, "-", "vn", lambda v, r: f"{r} is {v} decreased by 9",
        orderdesc="'x decreased by 9' means start with x and take 9 away: x - 9.")
reg_one(12, "the quotient of", "divide", "n", 5, "/", "vn", lambda v, r: f"{r} is the quotient of {v} and 5",
        orderdesc="The quotient of n and 5 is n divided by 5, with n first.")
reg_one(13, "more than", "add", "y", 10, "+", "vn", lambda v, r: f"{r} is 10 more than {v}")
reg_one(14, "the product of", "multiply", "t", 9, "*", "vn", lambda v, r: f"{r} is the product of 9 and {v}")
reg_one(15, "less than", "take away", "w", 6, "-", "vn", lambda v, r: f"{r} is 6 less than {v}",
        orderdesc="'6 less than w' means start with w and take 6 away, so w comes first: w - 6.")
reg_one(24, "divided by", "divide", "n", 10, "/", "nv", lambda v, r: f"{r} is 10 divided by {v}",
        orderdesc="'10 divided by n' means start with 10 and divide it by n: 10 ÷ n.")
reg_one(25, "half of", "divide by 2", "x", 2, "/", "vn", lambda v, r: f"{r} is half of {v}")

reg(7, ans="5n + 3", var="n",
    steps=["'The product of 5 and n' is 5n.", "'3 more than' that means add 3 to it: 5n + 3.", "So the expression is 5n + 3."],
    fit=lambda v, r: f"5 x {v} = {5 * v}, and 3 more than that is {r}",
    cands=[("5 + 3n", "5 + 3n multiplies n by 3, but the product is 5 times n."),
           ("5n - 3", "5n - 3 subtracts 3, but 'more than' means add."),
           ("3(5 + n)", "3(5 + n) adds 5 and n first and then multiplies by 3, but 5 and n are multiplied and then 3 is added.")])
reg(8, ans="2k - 7", var="k",
    steps=["'Twice a number k' is 2k.", "'7 less than' that means take 7 away from it: 2k - 7.", "So the expression is 2k - 7."],
    fit=lambda v, r: f"twice {v} is {2 * v}, and 7 less than that is {r}",
    cands=[("7 - 2k", "7 - 2k takes 2k away from 7; '7 less than 2k' means take 7 away from 2k."),
           ("2(k - 7)", "2(k - 7) takes 7 from k before doubling; the 7 is taken from the doubled number."),
           ("2k + 7", "2k + 7 adds, but 'less than' means subtract.")])
reg(9, ans="b + 5", var="b",
    steps=["Maria starts with b books.", "She buys 5 more, so add 5.", "So the expression is b + 5."],
    fit=lambda v, r: f"{v} books plus 5 more books is {r}",
    cands=[("b - 5", "b - 5 subtracts, but buying more books makes the number go up."),
           ("5b", "5b multiplies; she buys 5 more, she does not buy b groups of 5."),
           ("5 - b", "5 - b takes b away from 5, which does not match buying 5 more books.")])
reg(10, ans="2m + 4", var="m",
    steps=["Each mile costs $2, so m miles cost 2m dollars.", "The $4 is charged once, so add 4.", "So the total cost is 2m + 4."],
    fit=lambda v, r: f"{v} miles cost 2 x {v} = {2 * v} dollars, plus 4 is {r}",
    cands=[("4m + 2", "4m + 2 swaps the numbers: it charges $4 per mile and $2 once."),
           ("6m", "6m adds 4 and 2 and charges that for every mile, but the $4 is charged only once."),
           ("2 + 4 + m", "2 + 4 + m adds m instead of multiplying the miles by 2.")])
reg(18, ans="2x + 6", var="x",
    steps=["'Twice a number x' is 2x.", "'The sum of' 2x and 6 means add: 2x + 6.", "So the expression is 2x + 6."],
    fit=lambda v, r: f"twice {v} is {2 * v}, and the sum of that and 6 is {r}",
    cands=[("2x - 6", "2x - 6 subtracts, but 'sum' means add."),
           ("2(x + 6)", "2(x + 6) doubles the 6 as well; only the x is doubled."),
           ("x + 6", "x + 6 leaves out the 'twice'.")])
reg(19, ans="n ÷ 4 + 1", var="n",
    steps=["'The quotient of n and 4' is n ÷ 4.", "'Increased by 1' means add 1: n ÷ 4 + 1.", "So the expression is n ÷ 4 + 1."],
    fit=lambda v, r: f"{v} ÷ 4 = {v // 4}, and one more is {r}",
    cands=[("4n + 1", "4n + 1 multiplies n by 4, but a quotient is a division."),
           ("n + 4 + 1", "n + 4 + 1 adds 4 where the quotient needs n ÷ 4."),
           ("1 - n ÷ 4", "1 - n ÷ 4 takes the quotient away from 1, but 'increased by 1' means add 1 to it.")])
reg(20, ans="8 - 3m", var="m",
    steps=["'The product of 3 and m' is 3m.", "'8 minus' that means start at 8 and take away 3m: 8 - 3m.", "So the expression is 8 - 3m."],
    fit=lambda v, r: f"3 x {v} = {3 * v}, and 8 minus that is {r}",
    cands=[("3m - 8", "3m - 8 has the order backwards: it takes 8 away from 3m."),
           ("8 + 3m", "8 + 3m adds, but 'minus' means subtract."),
           ("3(8 - m)", "3(8 - m) takes m from 8 before multiplying; the 3 and m are multiplied first and then taken from 8.")])
reg(21, ans="x ÷ 2 + 4", var="x",
    steps=["'The quotient of x and 2' is x ÷ 2.", "'4 more than' that means add 4: x ÷ 2 + 4.", "So the expression is x ÷ 2 + 4."],
    fit=lambda v, r: f"{v} ÷ 2 = {v // 2}, and 4 more is {r}",
    cands=[("2x + 4", "2x + 4 multiplies x by 2, but a quotient is a division."),
           ("4 ÷ x + 2", "4 ÷ x + 2 divides 4 by x; the quotient of x and 2 is x ÷ 2."),
           ("x ÷ 4 + 2", "x ÷ 4 + 2 swaps the 4 and the 2.")])
reg(23, ans="3(y + 2)", var="y",
    steps=["'The sum of y and 2' is y + 2. It needs brackets because the adding happens first.",
           "'Three times' that sum means multiply the whole sum by 3: 3(y + 2).", "So the expression is 3(y + 2)."],
    fit=lambda v, r: f"{v} + 2 = {v + 2}, and 3 times that is {r}",
    cands=[("3y + 2", "3y + 2 multiplies only y by 3; the 2 is inside the sum that is tripled."),
           ("y + 2 + 3", "y + 2 + 3 adds 3 instead of multiplying by 3."),
           ("3y - 2", "3y - 2 subtracts, and it multiplies only y.")])
reg(26, ans="4k - 1", var="k",
    steps=["'The product of 4 and k' is 4k.", "'1 less than' that means take 1 away: 4k - 1.", "So the expression is 4k - 1."],
    fit=lambda v, r: f"4 x {v} = {4 * v}, and 1 less than that is {r}",
    cands=[("4k + 1", "4k + 1 adds, but 'less than' means subtract."),
           ("1 - 4k", "1 - 4k takes 4k away from 1; '1 less than 4k' means take 1 away from 4k."),
           ("4(k - 1)", "4(k - 1) takes 1 from k before multiplying; the 1 is taken from the product.")])
reg(28, ans="(a + 3) ÷ 2", var="a",
    steps=["'The sum of a and 3' is a + 3.", "'All divided by 2' means the whole sum is divided by 2, so the sum goes in brackets: (a + 3) ÷ 2.",
           "So the expression is (a + 3) ÷ 2."],
    fit=lambda v, r: f"{v} + 3 = {v + 3}, and {v + 3} ÷ 2 = {r}",
    cands=[("a + 3 ÷ 2", "a + 3 ÷ 2 has no brackets, so only the 3 is divided by 2."),
           ("a ÷ 2 + 3", "a ÷ 2 + 3 divides only a by 2 and adds 3 afterwards."),
           ("2(a + 3)", "2(a + 3) multiplies by 2, but the sum is divided by 2.")])
reg(29, ans="2n + 9", var="n",
    steps=["'Double a number n' is 2n.", "'Then add 9' means add 9 to that: 2n + 9.", "So the expression is 2n + 9."],
    fit=lambda v, r: f"double {v} is {2 * v}, and adding 9 gives {r}",
    cands=[("n + 9 + 2", "n + 9 + 2 adds 2 instead of doubling n."),
           ("2(n + 9)", "2(n + 9) adds 9 first and then doubles; we double first and then add 9."),
           ("9n + 2", "9n + 2 swaps the 2 and the 9.")])
reg(30, ans="15 - 2p", var="p",
    steps=["'Twice a number p' is 2p.", "'15 decreased by' that means start at 15 and take away 2p: 15 - 2p.", "So the expression is 15 - 2p."],
    fit=lambda v, r: f"twice {v} is {2 * v}, and 15 decreased by that is {r}",
    cands=[("2p - 15", "2p - 15 has the order backwards: it takes 15 away from 2p."),
           ("15 + 2p", "15 + 2p adds, but 'decreased by' means subtract."),
           ("2(15 - p)", "2(15 - p) takes p from 15 before doubling; the doubled p is taken from 15.")])
reg(31, ans="12h + 20", var="h",
    steps=["He earns $12 each hour, so h hours give 12h dollars.", "The $20 bonus is added once: 12h + 20.", "So his pay is 12h + 20."],
    fit=lambda v, r: f"{v} hours pay 12 x {v} = {12 * v} dollars, plus the 20 bonus is {r}",
    cands=[("20h + 12", "20h + 12 swaps the numbers: it pays $20 per hour and a $12 bonus."),
           ("12 + 20 + h", "12 + 20 + h adds h instead of multiplying the hours by 12."),
           ("32h", "32h adds 12 and 20 and multiplies by h, but the bonus is paid only once.")])
reg(32, ans="15b - 5", var="b",
    steps=["Each book costs $15, so b books cost 15b dollars.", "The $5 coupon is taken off once: 15b - 5.", "So her total cost is 15b - 5."],
    fit=lambda v, r: f"{v} books cost 15 x {v} = {15 * v} dollars, and the coupon takes off 5 to leave {r}",
    cands=[("15 - 5b", "15 - 5b puts the b on the coupon, but b is the number of books at $15."),
           ("5b - 15", "5b - 15 puts the b on the 5 and takes 15 away from it."),
           ("15b + 5", "15b + 5 adds $5, but a coupon takes money off.")])
reg(33, ans="s ÷ 4", var="s",
    steps=["Splitting s students equally into 4 groups is a division.", "Divide s by 4: s ÷ 4.", "So each group has s ÷ 4 students."],
    fit=lambda v, r: f"{v} students in 4 equal groups is {r} in each group",
    cands=[("4s", "4s multiplies, but splitting into equal groups divides."),
           ("s - 4", "s - 4 subtracts, but splitting equally is division."),
           ("s + 4", "s + 4 adds, but splitting equally is division.")])
reg(34, ans="2t - 3", var="t",
    steps=["'Twice his age' is 2t.", "'3 years younger than' that means take 3 away: 2t - 3.", "So her age is 2t - 3."],
    fit=lambda v, r: f"twice {v} is {2 * v}, and 3 years younger is {r}",
    cands=[("2t + 3", "2t + 3 adds 3, but 'younger' means take away."),
           ("3t - 2", "3t - 2 swaps the 2 and the 3."),
           ("t - 3", "t - 3 leaves out the doubling.")])
reg(35, ans="30m + 25", var="m",
    steps=["The $30 is paid every month, so m months cost 30m dollars.", "The $25 sign-up fee is paid once: 30m + 25.", "So the total cost is 30m + 25."],
    fit=lambda v, r: f"{v} months cost 30 x {v} = {30 * v} dollars, plus the 25 fee is {r}",
    cands=[("25m + 30", "25m + 30 swaps the numbers: it charges $25 a month and $30 once."),
           ("55m", "55m adds 25 and 30 and multiplies by m, but the sign-up fee is paid once."),
           ("30 + 25 + m", "30 + 25 + m adds m instead of multiplying the months by 30.")])
reg(36, ans="9 + t", var="t",
    steps=["The pizza costs $9.", "Each topping adds $1, so t toppings add t dollars.", "So the cost is 9 + t."],
    fit=lambda v, r: f"9 dollars plus {v} toppings at 1 dollar each is {r}",
    cands=[("9t + 1", "9t + 1 multiplies the pizza price by t and adds one topping."),
           ("9t", "9t multiplies the pizza price by t, as if the pizza were bought t times."),
           ("t - 9", "t - 9 takes 9 away from t, but toppings add to the cost.")])
reg(37, ans="x ÷ 3 + 2", var="x",
    steps=["Sharing x equally among 3 friends gives x ÷ 3 each.", "Each friend then gets 2 more, so add 2: x ÷ 3 + 2.", "So one friend's amount is x ÷ 3 + 2."],
    fit=lambda v, r: f"{v} ÷ 3 = {v // 3}, and 2 more is {r}",
    cands=[("3x + 2", "3x + 2 multiplies x by 3, but sharing divides."),
           ("(x + 2) ÷ 3", "(x + 2) ÷ 3 adds 2 before sharing, but the extra 2 comes after the sharing."),
           ("x ÷ 3 - 2", "x ÷ 3 - 2 subtracts, but each friend gets 2 more.")])
reg(38, ans="3(w + 4)", var="w",
    steps=["Each length is w + 4, and we take 3 of them.", "Three of (w + 4) is 3(w + 4). The brackets keep the 4 together with the w.", "So the total length is 3(w + 4)."],
    fit=lambda v, r: f"each length is {v} + 4 = {v + 4}, and 3 of them make {r}",
    cands=[("3w + 4", "3w + 4 multiplies only w by 3; the 4 must be tripled too."),
           ("w + 12", "w + 12 multiplies only the 4 by 3; the w must be tripled too."),
           ("3w + 12 + 3", "3w + 12 + 3 adds an extra 3 that is not in the problem.")])
reg(39, ans="d ÷ 2", var="d",
    steps=["Half of d is d divided by 2.", "Spending half leaves the other half: d ÷ 2.", "So she has d ÷ 2 left."],
    fit=lambda v, r: f"half of {v} dollars is {r} dollars",
    cands=[("d - 2", "d - 2 takes away 2 dollars, but she spent half, not 2 dollars."),
           ("2d", "2d doubles d, but she has less than d left."),
           ("d - 0.5", "d - 0.5 takes away 0.5 dollars, not half of d.")])
reg(40, ans="5m + 10", var="m",
    steps=["5 pages per minute for m minutes gives 5m pages.", "The 10 pages already done are added once: 5m + 10.", "So the pages printed is 5m + 10."],
    fit=lambda v, r: f"{v} minutes print 5 x {v} = {5 * v} pages, plus 10 is {r}",
    cands=[("10m + 5", "10m + 5 swaps the numbers: it prints 10 pages a minute and 5 already done."),
           ("15m", "15m adds 5 and 10 and multiplies by m, but the 10 pages are done only once."),
           ("5 + 10 + m", "5 + 10 + m adds m instead of multiplying the minutes by 5.")])

# word-choice questions (text answers)
TEXT34 = {
    "3-4-q16": dict(target="4 less than a number n",
                    steps=["The minus sign means subtract.", "n - 4 means start with n and take away 4.", "'4 less than a number n' says exactly that."],
                    check="Check: 'a number n minus 4' and '4 less than n' both mean n - 4.",
                    cands=[("a number n plus 4", "'plus' is adding, but the expression has a minus sign."),
                           ("4 times a number n", "'times' is multiplying, but the sign is minus."),
                           ("4 minus a number n", "'4 minus n' is 4 - n, the other way round.")]),
    "3-4-q17": dict(target="the product of 7 and x",
                    steps=["7x has no sign between 7 and x. A number written next to a letter means multiply.",
                           "So 7x is 7 times x.", "'The product of 7 and x' means 7 times x."],
                    check="Check: write 'the product of 7 and x' as symbols: 7 times x is 7x.",
                    cands=[("7 more than x", "'7 more than x' is x + 7, not 7x."),
                           ("7 less than x", "'7 less than x' is x - 7, not 7x."),
                           ("x divided by 7", "'x divided by 7' is x ÷ 7, not 7x.")]),
    "3-4-q22": dict(target="2 more than 5 times n",
                    steps=["5n means 5 times n.", "The + 2 means add 2.", "So 5n + 2 is 2 more than 5 times n."],
                    check="Check: write '2 more than 5 times n' as symbols: 5 times n is 5n, and 2 more is 5n + 2.",
                    cands=[("2 less than 5 times n", "'less than' means subtract, but the expression has a plus sign."),
                           ("5 more than n times 2", "'5 more than n times 2' is 2n + 5; the 5 and 2 are mixed up."),
                           ("5 less than 2 times n", "'5 less than 2 times n' is 2n - 5.")]),
    "3-4-q27": dict(target="x divided by 6",
                    steps=["The ÷ sign means divide.", "x ÷ 6 means x divided by 6.", "'x divided by 6' matches the expression."],
                    check="Check: write 'x divided by 6' as symbols: x ÷ 6.",
                    cands=[("6 times x", "'6 times x' is 6x, not x ÷ 6."),
                           ("6 more than x", "'6 more than x' is x + 6, not x ÷ 6."),
                           ("x minus 6", "'x minus 6' is x - 6, not x ÷ 6.")]),
}


def t3_4(q):
    if q["id"] in TEXT34:
        e = TEXT34[q["id"]]
        return dict(steps=e["steps"], check=e["check"], kind="text", target=e["target"], cands=e["cands"])
    e = T34.get(q["id"])
    if not e:
        return None
    check = sub_check(e["ans"], e["var"], e["fit"])
    return dict(steps=e["steps"], check=check, kind="expr", target=e["ans"], cands=e["cands"])


# ===================================================================== 3-6
def parse_terms(s):
    s = s.replace("−", "-").replace(" ", "")
    terms = []
    for m in re.finditer(r"([+-]?)(\d*)([a-z]*)", s):
        sign, num, var = m.groups()
        if not num and not var:
            continue
        c = int(num) if num else 1
        terms.append((-c if sign == "-" else c, var))
    return terms


def assign(vs):
    vals = {v: 2 + i for i, v in enumerate(sorted(vs))}
    text = " and ".join(f"{v} = {n}" for v, n in vals.items())
    return vals, text


def with_check(a_text, b_text):
    vs = set(letters(a_text)) | set(letters(b_text))
    vals, text = assign(vs)
    env = {k: Fraction(v) for k, v in vals.items()}
    return (f"With {text}: {a_text} = {fmt(eval_expr(a_text, env))} and {b_text} = {fmt(eval_expr(b_text, env))}.")


ORD = ["First", "Second", "Third", "Fourth"]


def expand_steps(a, terms, orig, ans, lead=None, final=None):
    steps = []
    if lead:
        steps.append(lead)
    listing = join_list([term_str(c, v, True) for c, v in terms])
    steps.append(f"Multiply {a} by each term inside the brackets: {listing}.")
    for i, (c, v) in enumerate(terms):
        k = abs(c)
        sign_note = " The minus sign stays." if c < 0 else ""
        if v:
            if k == 1:
                body = f"{ORD[i]} term: {a} times {v} is {a}{v}."
            else:
                body = f"{ORD[i]} term: {a} x {k} = {a * k}, so {a} times {k}{v} is {a * k}{v}."
        else:
            body = f"{ORD[i]} term: {a} x {k} = {a * k}."
        steps.append(body + sign_note)
    steps.append(final or f"So {orig} = {ans}.")
    return steps


def expand_cands(a, terms):
    n = len(terms)
    prods = [(a * c, v) for c, v in terms]
    out = []

    def add(ts, note):
        e = terms_str(ts)
        out.append((e, note.format(e=e)))
    add([prods[0]] + terms[1:], f"{{e}} multiplies only the first term by {a} and leaves the rest alone.")
    add(terms[:-1] + [prods[-1]], f"{{e}} multiplies only the last term by {a}.")
    if n >= 3:
        add(prods[:-1] + [terms[-1]], f"{{e}} forgets to multiply the last term by {a}.")
        add(prods[:-1], "{e} leaves out the last term.")
    if n == 2 and terms[1][0] > 0 and terms[0][0] > 0:
        add([prods[0], (terms[1][0] + a, terms[1][1])], f"{{e}} multiplies the first term but adds {a} to the second term instead of multiplying it.")
        add([(terms[0][0] + a, terms[0][1]), (terms[1][0] + a, terms[1][1])], f"{{e}} adds {a} to each term instead of multiplying.")
    if n == 2 and terms[1][0] < 0:
        add([prods[0], (-prods[1][0], prods[1][1])], "{e} changes the minus into a plus.")
    if n >= 2 and all(v for c, v in terms):
        out.append((f"{a}" + "".join(v for c, v in terms),
                    f"{a}" + "".join(v for c, v in terms) + f" multiplies the letters together; the {a} must multiply each term separately."))
    return out


def t3_6(q):
    t = q["question"].replace("−", "-")
    ch = q["choices"]
    m = re.fullmatch(r"Use the distributive property: (\d+)\((.+)\)", t)
    if m:
        a = int(m[1])
        terms = parse_terms(m[2])
        orig = f"{a}({m[2]})"
        ans = terms_str([(a * c, v) for c, v in terms])
        steps = expand_steps(a, terms, orig, ans)
        return dict(steps=steps, check=with_check(orig, ans), kind="expr", target=ans, cands=expand_cands(a, terms))
    m = re.fullmatch(r"A garden has 4 rows, each with \(x \+ 5\) plants\. Which expression gives the total, expanded\?", t)
    if m:
        a, terms = 4, parse_terms("x + 5")
        ans = terms_str([(a * c, v) for c, v in terms])
        steps = expand_steps(a, terms, "4(x + 5)", ans,
                             lead="There are 4 rows with (x + 5) plants in each, so the total is 4(x + 5).",
                             final=f"So the expanded total is {ans}.")
        return dict(steps=steps, check=with_check("4(x + 5)", ans), kind="expr", target=ans, cands=expand_cands(a, terms))
    m = re.fullmatch(r"Which is the same as (\d+)x \+ (\d+) written in factored form(?: using the GCF)?\?", t)
    if m:
        c1, c2 = int(m[1]), int(m[2])
        g = gcd(c1, c2)
        orig = f"{c1}x + {c2}"
        inner = terms_str([(c1 // g, "x"), (c2 // g, "")])
        ans = f"{g}({inner})"
        steps = [f"Find the greatest common factor of {c1} and {c2}: it is {g}.",
                 f"Divide each number by {g}: {c1} ÷ {g} = {c1 // g} and {c2} ÷ {g} = {c2 // g}.",
                 f"Write {g} outside the brackets and the leftovers inside: {ans}.",
                 f"So {orig} = {ans}."]
        check = (f"Check by multiplying back: {g} x {c1 // g} = {c1} and {g} x {c2 // g} = {c2}, which gives {orig}.")
        cands = []
        for d in range(2, c1 + 1):
            if c1 % d == 0:
                e = f"{d}({terms_str([(c1 // d, 'x'), (c2, '')])})"
                if not same_expr(e, ans):
                    cands.append((e, f"{e} takes {d} out of {c1}x only; the {c2} is left as it was, so it does not equal {orig}."))
        for d in range(2, min(c1, c2) + 1):
            if c1 % d == 0 and c2 % d == 0 and d != c1:
                e = f"{d}({terms_str([(1, 'x'), (c2 // d, '')])})"
                if not same_expr(e, ans):
                    cands.append((e, f"{e} divides {c1}x by {c1} instead of by {d}, so the number in front of x is lost."))
        e = f"{g}({terms_str([(c1 // g, 'x'), (c2 - g, '')])})"
        if not same_expr(e, ans):
            cands.append((e, f"{e} subtracts {g} from {c2} instead of dividing by {g}."))
        cands.append((f"x({c1} + {c2})", f"x({c1} + {c2}) takes out x, but {c2} has no x, so x is not a common factor."))
        return dict(steps=steps, check=check, kind="expr", target=ans, cands=cands)
    return None


# ===================================================================== 3-7
def parse_items(s):
    s = s.replace("−", "-")
    toks = re.findall(r"\d+|[a-z]|[()+\-]", s)

    def term_at(i, sign):
        num = None
        if toks[i].isdigit():
            num = int(toks[i])
            i += 1
        if i < len(toks) and toks[i] == "(":
            j = toks.index(")", i)
            inner = parse_flat(toks[i + 1:j])
            return ("g", sign * num, inner), j + 1
        var = ""
        if i < len(toks) and toks[i].isalpha():
            var = toks[i]
            i += 1
        return ("t", sign * (num if num is not None else 1), var), i

    def parse_flat(tk):
        out = []
        sign = 1
        k = 0
        while k < len(tk):
            if tk[k] == "+":
                sign = 1
                k += 1
            elif tk[k] == "-":
                sign = -1
                k += 1
            else:
                num = None
                if tk[k].isdigit():
                    num = int(tk[k])
                    k += 1
                var = ""
                if k < len(tk) and tk[k].isalpha():
                    var = tk[k]
                    k += 1
                out.append((sign * (num if num is not None else 1), var))
                sign = 1
        return out

    items = []
    i = 0
    sign = 1
    while i < len(toks):
        if toks[i] == "+":
            sign = 1
            i += 1
        elif toks[i] == "-":
            sign = -1
            i += 1
        else:
            it, i = term_at(i, sign)
            items.append(it)
            sign = 1
    return items


def flatten_items(items):
    out = []
    for it in items:
        if it[0] == "t":
            out.append((it[1], it[2]))
        else:
            out += [(it[1] * c, v) for c, v in it[2]]
    return out


def coef_expr(cs):
    s = str(cs[0])
    for c in cs[1:]:
        s += f" - {abs(c)}" if c < 0 else f" + {c}"
    return s


def tstr(c, v):
    return term_str(c, v, True)


def simp_str(terms):
    return terms_str(combine(terms))


def simplify_cands(items, flat, correct):
    out = []
    groups = {}
    order = []
    for c, v in flat:
        if v not in groups:
            groups[v] = []
            order.append(v)
        groups[v].append(c)
    vars_ = [v for v in order if v]
    has_const = "" in groups

    def add(e, note):
        out.append((e, note.replace("{e}", e)))

    # (Y) multiplied the letters / exponent of the total
    if len(vars_) == 1 and all(abs(c) == 1 for c in groups[vars_[0]]) and len(groups[vars_[0]]) >= 3 and not has_const \
            and all(c == 1 for c in groups[vars_[0]]):
        v = vars_[0]
        n = len(groups[v])
        add(f"{v}^{n}", f"{{e}} multiplies the letters ({' times '.join([v] * n)}) instead of adding the terms.")
    # (X) distribution slips
    if any(it[0] == "g" for it in items):
        for variant in ("first", "last"):
            f2 = []
            notes = []
            for it in items:
                if it[0] == "t":
                    f2.append((it[1], it[2]))
                else:
                    k, inner = it[1], it[2]
                    if variant == "first":
                        f2 += [(k * inner[0][0], inner[0][1])] + inner[1:]
                    else:
                        f2 += inner[:-1] + [(k * inner[-1][0], inner[-1][1])]
            word = "only the first term" if variant == "first" else "only the last term"
            add(simp_str(f2), f"{{e}} comes from multiplying {word} inside the brackets and leaving the other term alone.")
    # (P) product of the numbers in front
    for v in vars_:
        cs = groups[v]
        if len(cs) >= 2 and all(c > 0 for c in cs):
            prod = 1
            for c in cs:
                prod *= c
            new = []
            done = False
            for c, vv in flat:
                if vv == v:
                    if not done:
                        new.append((prod, v))
                        done = True
                else:
                    new.append((c, vv))
            add(simp_str(new), f"{{e}} comes from multiplying the numbers in front of {v} ({' x '.join(map(str, cs))} = {prod}) instead of adding them.")
    # (Q) wrong sign on one non-first term of a group
    seen_in_group = {}
    for idx, (c, v) in enumerate(flat):
        seen_in_group[v] = seen_in_group.get(v, 0) + 1
        if seen_in_group[v] >= 2:
            f2 = list(flat)
            f2[idx] = (-c, v)
            t_abs = tstr(abs(c), v)
            if c < 0:
                add(simp_str(f2), f"{{e}} comes from adding {t_abs} instead of subtracting it.")
            else:
                add(simp_str(f2), f"{{e}} comes from subtracting {t_abs} instead of adding it.")
    # (W) a bare letter (no number in front) left out
    bare = [(c, v) for c, v in flat if v and abs(c) == 1 and len(groups[v]) >= 2]
    if bare:
        f2 = [(c, v) for c, v in flat if not (v and abs(c) == 1 and len(groups[v]) >= 2)]
        bl = join_list([tstr(c, v) for c, v in bare])
        add(simp_str(f2), f"{{e}} leaves out {bl}, which has no number in front but means 1{bare[0][1]}.")
    # (S)(T) everything added together
    total = sum(c for c, v in flat)
    if len(vars_) == 1 and has_const:
        v = vars_[0]
        add(f"{total}{v}", f"{{e}} adds every number, including the number without a letter, and puts the {v} on the total.")
    if vars_ and has_const:
        add(str(total), "{e} adds all the numbers and drops the letters.")
    # (R) letter dropped after combining one group
    for v in vars_:
        if len(groups[v]) >= 2:
            f2 = []
            done = False
            for c, vv in flat:
                if vv == v:
                    if not done:
                        f2.append((sum(groups[v]), ""))
                        done = True
                else:
                    f2.append((c, vv))
            add(simp_str(f2), f"{{e}} adds the numbers in front of {v} but forgets to keep the letter {v}.")
    # (U) constants left out
    if vars_ and has_const:
        add(simp_str([(c, v) for c, v in flat if v]), "{e} leaves out the numbers that have no letter.")
    # (V) unlike letters joined
    if len(vars_) >= 2 and not has_const:
        s = sum(c for c, v in flat)
        add(f"{s}" + "".join(vars_), "{e} adds all the numbers in front and joins the letters, but unlike terms cannot be combined.")
    # (Y2) total written as an exponent
    if len(vars_) == 1 and not has_const and len(flat) >= 2:
        v = vars_[0]
        s = sum(groups[v])
        add(f"{v}^{s}", f"{{e}} writes the total {s} as an exponent; adding like terms changes the number in front of the letter, not the exponent.")
    # (Z) last term left out
    if len(items) >= 2:
        f2 = flatten_items(items[:-1])
        last = items[-1]
        lt = tstr(last[1], last[2]) if last[0] == "t" else None
        if lt:
            add(simp_str(f2), f"{{e}} leaves out the last term, {lt}.")
    return out


def t3_7(q):
    t = q["question"].replace("−", "-")
    m = re.fullmatch(r"Simplify: (.+)", t)
    lead = None
    if m:
        expr = m[1]
    else:
        m = re.fullmatch(r"The perimeter of a triangle is (.+)\. Simplify it\.", t)
        if m:
            expr = m[1]
            lead = f"The perimeter is the sum of the three sides: {expr}."
        elif t == "Which terms are like terms?":
            return like_terms(q)
        else:
            return None
    items = parse_items(expr)
    flat = flatten_items(items)
    groups = {}
    order = []
    for c, v in flat:
        if v not in groups:
            groups[v] = []
            order.append(v)
        groups[v].append(c)
    ans = simp_str(flat)
    steps = []
    if lead:
        steps.append(lead)
    pieces = []
    for v in order:
        if len(groups[v]) >= 2:
            if v:
                pieces.append(f"the {v} terms: " + join_list([tstr(c, v) for c in groups[v]]))
            else:
                pieces.append("the numbers: " + join_list([str(c) for c in groups[v]]))
    has_g = any(it[0] == "g" for it in items)
    if has_g:
        parts = []
        for it in items:
            if it[0] == "g":
                k, inner = it[1], it[2]
                exp = terms_str([(k * c, v) for c, v in inner])
                inn = terms_str(inner)
                parts.append(f"{abs(k)}({inn}) = {exp}")
        steps.append("Use the distributive property first: " + "; ".join(parts) + f". The expression is now {terms_str(flat)}.")
    if pieces:
        steps.append("Like terms have the same letter part. Find them: " + "; ".join(pieces) + ".")
    bare_note = any(v and abs(c) == 1 and len(groups[v]) >= 2 for c, v in flat)
    for v in order:
        cs = groups[v]
        if len(cs) < 2:
            continue
        if v:
            note = f" ({v} means 1{v})" if any(abs(c) == 1 for c in cs) else ""
            steps.append(f"Combine the {v} terms{note}: {coef_expr(cs)} = {sum(cs)}, so these terms make {tstr(sum(cs), v)}.")
        else:
            steps.append(f"Combine the numbers: {coef_expr(cs)} = {sum(cs)}.")
    steps.append(f"So the simplified expression is {ans}.")
    check = with_check(expr, ans)
    cands = simplify_cands(items, flat, ans)
    return dict(steps=steps, check=check, kind="expr", target=ans, cands=cands)


def like_terms(q):
    ch = q["choices"]
    pair = {L: ch[L] for L in "ABCD"}
    steps = ["Like terms have exactly the same letter part (same letters with the same exponents).",
             "Look at the letter part of each pair: 3x and 5 (x, none), 4x and 7x (x, x), 2x and 2y (x, y), x and x^2 (x, x^2).",
             "Only 4x and 7x have the same letter part.", "So the like terms are 4x and 7x."]
    check = "Check: 4x + 7x = 11x works because both are x terms; 2x + 2y cannot be added into one term."
    cands = [("2x and 2y", "2x and 2y match only because of the 2s in front; like terms need the same letter, not the same number."),
             ("x and x^2", "x and x^2 both contain x, but x^2 has an exponent, so the letter parts are different.")]
    return dict(steps=steps, check=check, kind="text", target="4x and 7x", cands=cands)
