"""Writes steps / check / mistakes for lesson 1-7 of t1.json (hand-written by question,
every answer and every wrong-choice value re-computed here and asserted against the key).
Usage: python3 tools/steps_t1_7_run.py"""
import json
import os
import re
from fractions import Fraction as Fr

ROOT = os.path.join(os.path.dirname(__file__), "..")
PATH = os.path.join(ROOT, "data/books/math-practice/t1.json")
LESSON = "1-7"


def N(s, d=1):
    return Fr(s) / d


def choice_value(text):
    """First number in a choice text: mixed number, fraction or decimal."""
    t = text.replace("$", "").replace(",", "")
    m = re.match(r"\s*(\d+) (\d+)/(\d+)", t)
    if m:
        return int(m.group(1)) + Fr(int(m.group(2)), int(m.group(3)))
    m = re.match(r"\s*(\d+/\d+)", t)
    if m:
        return Fr(m.group(1))
    m = re.match(r"\s*(\d+(?:\.\d+)?)", t)
    return Fr(m.group(1)) if m else None


# id -> (computed answer, steps, check, {letter: (computed wrong value, sentence)})
Q = {}


def add(n, answer, steps, check, mistakes=None):
    Q["1-7-q%d" % n] = (answer, steps, check, mistakes or {})


add(1, N(6),
    ["How many pieces fit means divide the ribbon by one piece: 3/4 / 1/8.",
     "Keep the first fraction, change / to x, and flip the second fraction: 3/4 x 8/1.",
     "Multiply the tops: 3 x 8 = 24. Multiply the bottoms: 4 x 1 = 4. That gives 24/4.",
     "Divide: 24 / 4 = 6.",
     "So you get 6 pieces."],
    "Check: 6 x 1/8 = 6/8, which is 3/4, the length of the ribbon.")

add(2, N(5),
    ["Each apple costs $1.25, so multiply the price by the number of apples: 1.25 x 4.",
     "Ignore the decimal point and multiply: 125 x 4 = 500.",
     "1.25 has 2 decimal places, so the answer has 2: 5.00.",
     "So 4 apples cost $5.00."],
    "Check: 5.00 / 4 = 1.25, the price of one apple.",
    {"B": (N(4) + N("0.25"), "This is 1 x 4 = 4 plus 0.25 left as it was. The 0.25 must also be multiplied by 4."),
     "C": (N("1.25") + 4, "This is 4 + 1.25 = 5.25. Apples at a price each means multiply, not add."),
     "D": (N(4), "This is 1 x 4 = 4. The 0.25 part of the price was left out.")})

add(3, N("12.55"),
    ["How much is left means subtract: 20.00 - 7.45.",
     "Line up the decimal points and subtract: 20.00 - 7.45 = 12.55.",
     "So $12.55 is left."],
    "Check: 12.55 + 7.45 = 20.00, the money you started with.")

add(4, N(1) / 3,
    ["Half of the recipe means multiply by 1/2: 1/2 x 2/3.",
     "Multiply the tops: 1 x 2 = 2. Multiply the bottoms: 2 x 3 = 6. That gives 2/6.",
     "Divide the top and the bottom by 2: 2/6 = 1/3.",
     "So you need 1/3 cup of sugar."],
    "Check: 2 x 1/3 = 2/3, which is the whole recipe.",
    {"B": (N(2) / 3 * 2, "This is 2/3 x 2 = 4/3, which is 1 1/3. That doubles the recipe. Half means multiply by 1/2."),
     "C": (N(2) / 6, "2/6 is the right answer before simplifying, but it is not in simplest form. Divide the top and bottom by 2 to get 1/3. It is also less than 1/2, not more."),
     "D": (N(2) / 3 * 2, "This is 2/3 x 2 = 4/3. That doubles the recipe. Half means multiply by 1/2.")})

add(5, N(15),
    ["In total, each day for 6 days means multiply: 2.5 x 6.",
     "Ignore the decimal point and multiply: 25 x 6 = 150.",
     "2.5 has 1 decimal place, so the answer has 1: 15.0.",
     "So the runner goes 15 miles."],
    "Check: 15 / 6 = 2.5, the miles for one day.",
    {"A": (N("2.5") + 6, "This is 2.5 + 6 = 8.5. A distance each day for 6 days means multiply, not add."),
     "B": (N(12) + N("0.5"), "This is 2 x 6 = 12 plus 0.5 left as it was. The 0.5 must also be multiplied by 6.")})

add(6, N(6),
    ["Write 4 1/2 as a fraction: 4 x 2 + 1 = 9, so it is 9/2.",
     "How many servings means divide: 9/2 / 3/4.",
     "Keep the first fraction, change / to x, and flip the second fraction: 9/2 x 4/3.",
     "Multiply the tops: 9 x 4 = 36. Multiply the bottoms: 2 x 3 = 6. That gives 36/6.",
     "Divide: 36 / 6 = 6.",
     "So there are 6 servings."],
    "Check: 6 x 3/4 = 18/4, which is 4 1/2 pounds, the whole bag.")

add(7, N("2.8"),
    ["Sharing equally means divide: 8.40 / 3.",
     "Ignore the decimal point and divide: 840 / 3 = 280.",
     "8.40 has 2 decimal places, so put 2 back: 2.80.",
     "So each friend gets $2.80."],
    "Check: 2.80 x 3 = 8.40, the whole amount.")

add(8, N(7),
    ["Cost is pounds times price per pound: 3.5 x 2.00.",
     "Multiply: 3.5 x 2 = 7.0.",
     "So the cost is $7.00."],
    "Check: 7.00 / 2.00 = 3.5, the pounds of grapes.",
    {"A": (N("3.5") + 2, "This is 3.5 + 2 = 5.5. A price per pound means multiply, not add."),
     "B": (N(3) * 2, "This is 3 x 2 = 6. The 0.5 pound was left out.")})

add(9, N(1) / 2,
    ["How much is left means subtract: 5/6 - 1/3.",
     "Make the bottoms the same. 1/3 = 2/6, because 1 x 2 = 2 and 3 x 2 = 6.",
     "Subtract the tops: 5/6 - 2/6 = 3/6.",
     "Divide the top and the bottom by 3: 3/6 = 1/2.",
     "So 1/2 meter is left."],
    "Check: 1/2 is 3/6 and 1/3 is 2/6. Add them: 3/6 + 2/6 = 5/6, the board you started with.",
    {"B": (N(4) / 3, "This subtracts the tops (5 - 1 = 4) and the bottoms (6 - 3 = 3) to get 4/3. Fractions need the same bottom first, and then only the tops are subtracted."),
     "D": (N(4) / 6, "This subtracts only the tops, 5 - 1 = 4, over the 6 without changing 1/3 to 2/6. The tops should be 5 - 2 = 3. 4/6 = 2/3.")})

add(10, N(6),
    ["8 bottles with 0.75 liter each means multiply: 0.75 x 8.",
     "Ignore the decimal point and multiply: 75 x 8 = 600.",
     "0.75 has 2 decimal places, so the answer has 2: 6.00.",
     "So 8 bottles hold 6 liters."],
    "Check: 6 / 8 = 0.75, the liters in one bottle.")

add(11, N(16),
    ["How many slices fit in 2 pizzas means divide: 2 / 1/8.",
     "Keep 2, change / to x, and flip 1/8 to 8/1: 2 x 8/1.",
     "Multiply: 2 x 8 = 16.",
     "So there are 16 slices."],
    "Check: 16 x 1/8 = 16/8, which is 2 whole pizzas.",
    {"B": (N(8), "8 slices is only 1 pizza. There are 2 pizzas, so 2 x 8 = 16."),
     "C": (N(2) + 8, "This is 2 + 8 = 10. How many slices fit means divide, not add.")})

add(12, N("4.25"),
    ["5 pens at $0.85 each means multiply: 0.85 x 5.",
     "Ignore the decimal point and multiply: 85 x 5 = 425.",
     "0.85 has 2 decimal places, so the answer has 2: 4.25.",
     "So 5 pens cost $4.25."],
    "Check: 4.25 / 5 = 0.85, the price of one pen.",
    {"B": (N("0.8") * 5 + N("0.05"), "This is 0.8 x 5 = 4 plus 0.05 left as it was. The 0.05 must also be multiplied by 5.")})

add(13, N("31.25"),
    ["How much is left means subtract: 50.00 - 18.75.",
     "Line up the decimal points and subtract: 50.00 - 18.75 = 31.25.",
     "So $31.25 is left."],
    "Check: 31.25 + 18.75 = 50.00, the money you started with.")

add(14, N(3) / 2,
    ["A double batch means 2 times as much: 3/4 x 2.",
     "Write 2 as 2/1: 3/4 x 2/1.",
     "Multiply the tops: 3 x 2 = 6. Multiply the bottoms: 4 x 1 = 4. That gives 6/4.",
     "Divide the top and the bottom by 2: 6/4 = 3/2.",
     "3/2 is 3 / 2, which is 1 with 1 left over, so it is 1 1/2.",
     "So you need 1 1/2 cups of flour."],
    "Check: 3/2 / 2 = 3/4, the flour for one batch.",
    {"A": (N(3) / 4 / 2, "This is 3/4 / 2 = 3/8. That cuts the recipe in half. A double batch means multiply by 2.")})

add(15, N(6),
    ["1.2 gallons each hour for 5 hours means multiply: 1.2 x 5.",
     "Ignore the decimal point and multiply: 12 x 5 = 60.",
     "1.2 has 1 decimal place, so the answer has 1: 6.0.",
     "So the car uses 6 gallons."],
    "Check: 6 / 5 = 1.2, the gallons for one hour.",
    {"A": (N("1.2") + 5, "This is 1.2 + 5 = 6.2. Gallons each hour for 5 hours means multiply, not add."),
     "B": (N(5) + N("0.2"), "This is 1 x 5 = 5 plus 0.2 left as it was. The 0.2 must also be multiplied by 5.")})

add(16, N(8),
    ["How many bags means divide: 6 / 3/4.",
     "Keep 6, change / to x, and flip 3/4 to 4/3: 6 x 4/3.",
     "Multiply the tops: 6 x 4 = 24. The bottom stays 3. That gives 24/3.",
     "Divide: 24 / 3 = 8.",
     "So you can fill 8 bags."],
    "Check: 8 x 3/4 = 24/4, which is 6 pounds, the whole bag.")

add(17, N("6.5"),
    ["Sharing equally means divide: 26.00 / 4.",
     "Dividing 26 by 4 gives 6 with 2 left over.",
     "Divide the 2 left over: 2.00 / 4 = 0.50.",
     "Add: 6 + 0.50 = 6.50.",
     "So each friend pays $6.50."],
    "Check: 6.50 x 4 = 26.00, the whole bill.",
    {"A": (N(6), "This stops at 6 and ignores the 2 left over from 26 / 4. Keep dividing the 2 dollars to get the 0.50.")})

add(18, N(10),
    ["Cost is pounds times price per pound: 2.5 x 4.00.",
     "Ignore the decimal point and multiply: 25 x 4 = 100.",
     "2.5 has 1 decimal place, so the answer has 1: 10.0.",
     "So the cost is $10.00."],
    "Check: 10.00 / 4.00 = 2.5, the pounds of cheese.",
    {"D": (N(2) * 4, "This is 2 x 4 = 8. The 0.5 pound was left out.")})

add(19, N(5) / 8,
    ["How much is left means subtract: 7/8 - 1/4.",
     "Make the bottoms the same. 1/4 = 2/8, because 1 x 2 = 2 and 4 x 2 = 8.",
     "Subtract the tops: 7/8 - 2/8 = 5/8.",
     "5/8 is already in simplest form.",
     "So 5/8 meter is left."],
    "Check: 5/8 + 2/8 = 7/8, the rope you started with.",
    {"B": (N(6) / 8, "This subtracts 1 from 7 without changing 1/4 to 2/8, which gives 6/8 = 3/4. The tops must be 7 - 2 = 5."),
     "C": (N(6) / 8, "This subtracts 1 from 7 without changing 1/4 to 2/8. The tops must be 7 - 2 = 5.")})

add(20, N(3),
    ["15 juice boxes with 0.2 liter each means multiply: 0.2 x 15.",
     "Ignore the decimal point and multiply: 2 x 15 = 30.",
     "0.2 has 1 decimal place, so the answer has 1: 3.0.",
     "So 15 juice boxes hold 3 liters."],
    "Check: 3 / 15 = 0.2, the liters in one box.",
    {"D": (N(30), "This is 2 x 15 = 30 with the decimal point forgotten. 0.2 has 1 decimal place, so the answer has 1.")})

add(21, N(26),
    ["8 weeks at $3.25 each week means multiply: 3.25 x 8.",
     "Ignore the decimal point and multiply: 325 x 8 = 2600.",
     "3.25 has 2 decimal places, so the answer has 2: 26.00.",
     "So she saves $26.00."],
    "Check: 26.00 / 8 = 3.25, the amount for one week.",
    {"A": (N(3) * 8, "This is 3 x 8 = 24. The $0.25 part was left out.")})

add(22, N(5),
    ["How many posters fit means divide: 2 1/2 / 1/2.",
     "Write 2 1/2 as a fraction: 2 x 2 + 1 = 5, so it is 5/2.",
     "Keep 5/2, change / to x, and flip 1/2 to 2/1: 5/2 x 2/1.",
     "Multiply the tops: 5 x 2 = 10. Multiply the bottoms: 2 x 1 = 2. That gives 10/2.",
     "Divide: 10 / 2 = 5.",
     "So 5 posters fill the wall."],
    "Check: 5 x 1/2 = 5/2, which is 2 1/2 meters, the height of the wall.",
    {"B": (N(2) / N(1, 2), "This divides only the 2 whole meters: 2 / 1/2 = 4. The extra 1/2 meter holds one more poster.")})

add(23, N("37.5"),
    ["3 books at $12.50 each means multiply: 12.50 x 3.",
     "Ignore the decimal point and multiply: 1250 x 3 = 3750.",
     "12.50 has 2 decimal places, so the answer has 2: 37.50.",
     "So 3 books cost $37.50."],
    "Check: 37.50 / 3 = 12.50, the price of one book.",
    {"A": (N(36) + N("0.5"), "This is 12 x 3 = 36 plus 0.50 left as it was. The 0.50 must also be multiplied by 3."),
     "D": (N(12) * 3, "This is 12 x 3 = 36. The $0.50 part was left out.")})

add(24, N(6),
    ["One school day is to school and back home: 0.6 + 0.6 = 1.2 miles.",
     "5 school days means multiply: 1.2 x 5.",
     "Ignore the decimal point and multiply: 12 x 5 = 60.",
     "1.2 has 1 decimal place, so the answer has 1: 6.0.",
     "So you walk 6 miles."],
    "Check: 6 / 5 = 1.2 miles a day, and 1.2 / 2 = 0.6 mile each way.",
    {"C": (N("0.6") * 5, "This is 0.6 x 5 = 3. That counts only the walk to school. You also walk home each day.")})

add(25, N(1) / 4,
    ["Shared equally by 3 people means divide: 3/4 / 3.",
     "Write 3 as 3/1. Keep 3/4, change / to x, and flip 3/1 to 1/3: 3/4 x 1/3.",
     "Multiply the tops: 3 x 1 = 3. Multiply the bottoms: 4 x 3 = 12. That gives 3/12.",
     "Divide the top and the bottom by 3: 3/12 = 1/4.",
     "So each person gets 1/4 pound."],
    "Check: 1/4 x 3 = 3/4, the whole bag.",
    {"A": (N(3) / 4 * 3, "This is 3/4 x 3 = 9/4. Sharing means divide, not multiply.")})

add(26, N("8"),
    ["The 12.5 gallons is how much the tank can hold. It is not needed to find how much is in it now.",
     "Start with 3.2 gallons and add 4.8 gallons: 3.2 + 4.8 = 8.0.",
     "So there are 8.0 gallons in the tank now."],
    "Check: 8.0 - 4.8 = 3.2, the gallons it started with.")

add(27, N(6),
    ["Write 1 1/2 as a fraction: 1 x 2 + 1 = 3, so it is 3/2.",
     "4 mornings means multiply: 3/2 x 4.",
     "Write 4 as 4/1. Multiply the tops: 3 x 4 = 12. Multiply the bottoms: 2 x 1 = 2. That gives 12/2.",
     "Divide: 12 / 2 = 6.",
     "So Lia jogs 6 miles."],
    "Check: 6 / 4 = 3/2, which is 1 1/2 miles for one morning.",
    {"B": (N(3) / 2 + 4, "This adds instead of multiplying: 3/2 + 4 = 11/2, which is 5 1/2. Each morning for 4 mornings means multiply."),
     "C": (N(4) + N(1, 2), "This is 1 x 4 = 4 plus the 1/2 left as it was. The 1/2 must also be multiplied by 4.")})

add(28, N(7),
    ["Write 5 1/4 as a fraction: 5 x 4 + 1 = 21, so it is 21/4.",
     "How many pieces means divide: 21/4 / 3/4.",
     "Keep the first fraction, change / to x, and flip the second fraction: 21/4 x 4/3.",
     "Multiply the tops: 21 x 4 = 84. Multiply the bottoms: 4 x 3 = 12. That gives 84/12.",
     "Divide: 84 / 12 = 7.",
     "So you get 7 pieces."],
    "Check: 7 x 3/4 = 21/4, which is 5 1/4 feet, the whole board.")

add(29, N("6.25"),
    ["First find the cost of the apples: 1.50 x 2.5.",
     "Ignore the decimal points and multiply: 150 x 25 = 3750.",
     "1.50 has 2 decimal places and 2.5 has 1, so the answer has 3: 3.750, which is 3.75.",
     "Change is what is left from $10: 10.00 - 3.75 = 6.25.",
     "So the change is $6.25."],
    "Check: 6.25 + 3.75 = 10.00, the money you paid.")

add(30, N(16),
    ["Of means multiply: 2/3 x 24.",
     "Write 24 as 24/1. Multiply the tops: 2 x 24 = 48. Multiply the bottoms: 3 x 1 = 3. That gives 48/3.",
     "Divide: 48 / 3 = 16.",
     "So 16 students are girls."],
    "Check: 24 - 16 = 8 boys, and 8 is 1/3 of 24, so the girls are 2/3.",
    {"B": (N(24) / 3, "This is 24 / 3 = 8, which is only 1/3 of the class. You need 2 of those thirds, so 2 x 8 = 16.")})

add(31, "division",
    ["The question asks how many 1/2 cup scoops fit into 3 cups.",
     "How many fit means divide the total by the size of one scoop: 3 / 1/2.",
     "Keep 3, change / to x, and flip 1/2 to 2/1: 3 x 2/1 = 6, so there are 6 scoops.",
     "So the operation is division."],
    "Check: 6 x 1/2 = 3, so 6 scoops of 1/2 cup do fill 3 cups.")

add(32, N("11.4"),
    ["Splitting evenly means divide: 45.60 / 4.",
     "Ignore the decimal point and divide: 4560 / 4 = 1140.",
     "45.60 has 2 decimal places, so put 2 back: 11.40.",
     "So each person pays $11.40."],
    "Check: 11.40 x 4 = 45.60, the whole bill.")

add(33, N("1.5"),
    ["6 hours at 0.25 liter an hour means multiply: 0.25 x 6.",
     "Ignore the decimal point and multiply: 25 x 6 = 150.",
     "0.25 has 2 decimal places, so the answer has 2: 1.50, which is 1.5.",
     "So the tank loses 1.5 liters."],
    "Check: 1.5 / 6 = 0.25, the liters lost in one hour.")

add(34, N(11) / 4,
    ["Write both as fractions. 4 1/2: 4 x 2 + 1 = 9, so 9/2. 1 3/4: 1 x 4 + 3 = 7, so 7/4.",
     "Make the bottoms the same: 9/2 = 18/4, because 9 x 2 = 18 and 2 x 2 = 4.",
     "Subtract the tops: 18/4 - 7/4 = 11/4.",
     "Write 11/4 as a mixed number: 11 divided by 4 is 2 with 3 left over, so 2 3/4.",
     "So 2 3/4 yards are left."],
    "Check: 11/4 + 7/4 = 18/4, which is 4 1/2 yards, the fabric you started with.",
    {"A": (N(4) - 1, "This is 4 - 1 = 3 and ignores the fractions 1/2 and 3/4."),
     "B": (N(4) - 1 + (N(3) / 4 - N(1, 2)), "This subtracts the wholes (4 - 1 = 3) and then takes the smaller fraction from the larger: 3/4 - 1/2 = 1/4. But 1/2 is less than 3/4, so you must borrow 1 whole first.")})

add(35, N(3),
    ["20 stickers at $0.15 each means multiply: 0.15 x 20.",
     "Ignore the decimal point and multiply: 15 x 20 = 300.",
     "0.15 has 2 decimal places, so the answer has 2: 3.00.",
     "So 20 stickers cost $3.00."],
    "Check: 3.00 / 20 = 0.15, the price of one sticker.")

add(36, N(1) / 2,
    ["Of means multiply: 2/3 x 3/4.",
     "Multiply the tops: 2 x 3 = 6. Multiply the bottoms: 3 x 4 = 12. That gives 6/12.",
     "Divide the top and the bottom by 6: 6/12 = 1/2.",
     "So 1/2 acre is corn."],
    "Check: the 3s cancel, which leaves 2/1 x 1/4 = 2/4, and 2/4 is 1/2.")

add(37, N("0.75"),
    ["How much is left means subtract. Line up the decimal points: 2.25 - 1.50.",
     "Subtract: 2.25 - 1.50 = 0.75.",
     "So 0.75 hour is left."],
    "Check: 0.75 + 1.50 = 2.25, the length of the movie.")

add(38, N("10.5"),
    ["Total means add: 4.50 + 3.25 + 2.75.",
     "Add the first two: 4.50 + 3.25 = 7.75.",
     "Add the third: 7.75 + 2.75 = 10.50.",
     "So the total weight is 10.5 lb."],
    "Check: 3.25 + 2.75 = 6.00, and 4.50 + 6.00 = 10.50.")

add(39, N(6),
    ["Write 2 1/4 as a fraction: 2 x 4 + 1 = 9, so it is 9/4.",
     "How many cups means divide: 9/4 / 3/8.",
     "Keep the first fraction, change / to x, and flip the second fraction: 9/4 x 8/3.",
     "Multiply the tops: 9 x 8 = 72. Multiply the bottoms: 4 x 3 = 12. That gives 72/12.",
     "Divide: 72 / 12 = 6.",
     "So you can fill 6 cups."],
    "Check: 6 x 3/8 = 18/8, which is 9/4, or 2 1/4 liters, the whole jug.")

add(40, N(81),
    ["6 hours at $13.50 an hour means multiply: 13.50 x 6.",
     "Ignore the decimal point and multiply: 1350 x 6 = 8100.",
     "13.50 has 2 decimal places, so the answer has 2: 81.00.",
     "So the worker earns $81.00."],
    "Check: 81.00 / 6 = 13.50, the pay for one hour.",
    {"B": (N(13) * 6, "This is 13 x 6 = 78. The $0.50 part of the hourly pay was left out.")})


def main():
    data = json.load(open(PATH))
    qs = data[LESSON]["questions"]
    assert len(qs) == 40 and len(Q) == 40
    skipped = []
    for q in qs:
        ans, steps, check, mist = Q[q["id"]]
        key = q["choices"][q["correctAnswer"]]
        if ans == "division":
            ok = key.strip().lower() == "division"
        else:
            ok = choice_value(key) == ans
        if not ok:
            skipped.append((q["id"], key, ans))
            continue
        notes = {}
        for letter, (val, sentence) in mist.items():
            assert letter != q["correctAnswer"], (q["id"], letter)
            cv = choice_value(q["choices"][letter])
            assert cv == val, (q["id"], letter, q["choices"][letter], val)
            notes[letter] = sentence
        q["steps"] = steps
        q["check"] = check
        if notes:
            q["mistakes"] = notes
    with open(PATH, "w") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False))
    print("skipped:", skipped)


if __name__ == "__main__":
    main()
