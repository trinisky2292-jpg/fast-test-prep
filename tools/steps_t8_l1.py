"""Lesson 8-1 (statistical questions). Written by hand, question by question.
Pick-type questions use one template filled with a hand-written reason per choice."""
from steps_t8_common import result, key_text

RULE_S = "A statistical question is one where the answers vary: different people or things give different answers."
RULE_N = "A question that is NOT statistical has one fixed answer. A statistical question has answers that vary."

# kind S = the key is the statistical one; kind N = the key is the one that is NOT statistical.
# For S: key reason = why it varies, other reasons = why they are fixed.
# For N: key reason = why it is fixed, other reasons = why they vary.
PICK = {
    1: ("S", {"A": "June always has 30 days", "B": "6th graders sleep different amounts",
              "C": "water boils at one set temperature", "D": "a hexagon always has 6 sides"}),
    3: ("S", {"A": "your party has one date", "B": "students spend different amounts of time on homework",
              "C": "one foot is always 12 inches", "D": "Florida has one capital"}),
    4: ("N", {"A": "classmates read different numbers of books", "B": "players have different heights",
              "C": "7 times 8 is always 56", "D": "bus rides take different amounts of time"}),
    6: ("S", {"A": "it asks about only one person", "B": "it asks about only one clerk",
              "C": "students in a class wear different shoe sizes", "D": "only one size is the smallest"}),
    8: ("S", {"A": "it asks about only one person, you", "B": "each student drinks a different amount",
              "C": "it has one yes-or-no answer and no count", "D": "a gallon always holds the same number of cups"}),
    9: ("N", {"A": "teens send different numbers of texts", "B": "pure water always freezes at 0 degrees Celsius",
              "C": "commuters travel different distances", "D": "students have different numbers of siblings"}),
    11: ("S", {"A": "runners finish in different times", "B": "the movie has one start time",
               "C": "a pound is always 16 ounces", "D": "only one number comes after 99"}),
    12: ("N", {"A": "players have different heights", "B": "students send different numbers of texts",
               "C": "the speed limit is one fixed number", "D": "classmates have different numbers of cousins"}),
    13: ("S", {"A": "one stamp has one price", "B": "players score different numbers of goals",
               "C": "a mile is always 5,280 feet", "D": "water freezes at one set temperature"}),
    15: ("S", {"A": "it asks about only one person", "B": "the school is either on Oak Street or it is not",
               "C": "students live different distances from school", "D": "the city has one number of schools"}),
    16: ("S", {"A": "a bicycle always has 2 wheels", "B": "an hour always has 60 minutes",
               "C": "the town has one area code", "D": "trees have different heights"}),
    17: ("N", {"A": "students read different numbers of pages", "B": "a spider always has 8 legs",
               "C": "students have different hair lengths", "D": "students have different numbers of apps"}),
    18: ("S", {"A": "the class has one grade level", "B": "the class has one teacher",
               "C": "the class has one room number", "D": "students exercise different amounts"}),
    19: ("S", {"A": "4 quarters always make a dollar", "B": "a right angle is always 90 degrees",
               "C": "daily high temperatures change from day to day", "D": "today has one date"}),
    20: ("N", {"A": "students have different numbers of siblings", "B": "the word mathematics always has 11 letters",
               "C": "workers sleep different numbers of hours", "D": "players score different numbers of points"}),
    22: ("S", {"A": "it asks about only one person, you", "B": "it asks about only one vet",
               "C": "families on a street have different numbers of pets", "D": "the apartment rule is one number"}),
    24: ("S", {"A": "it asks one yes-or-no question about one person", "B": "it has one yes-or-no answer",
               "C": "players jump different heights", "D": "the gym ceiling has one height"}),
    25: ("N", {"A": "students read for different amounts of time", "B": "pi to two decimal places is always 3.14",
               "C": "students have different heights", "D": "athletes can do different numbers of push-ups"}),
    27: ("S", {"A": "Mount Everest has one height", "B": "a triangle always has 3 sides",
               "C": "gold has one chemical symbol", "D": "students type at different speeds"}),
    31: ("S", {"A": "Florida became a state in one year", "B": "the aquarium holds one exact number of fish right now",
               "C": "employees work different numbers of hours", "D": "oxygen has one atomic number"}),
    33: ("S", {"A": "the human body has one fixed number of bones", "B": "students keep different numbers of books",
               "C": "the square root of 64 is always 8", "D": "our solar system has one fixed number of planets"}),
    34: ("N", {"A": "bus riders wait different amounts of time", "B": "a square with side 5 always has a perimeter of 20",
               "C": "children drink different numbers of glasses", "D": "people walk different numbers of steps"}),
    36: ("N", {"A": "neighbors have different numbers of pets", "B": "backpacks have different weights",
               "C": "three hours is always 180 minutes", "D": "students have different heights"}),
    38: ("S", {"A": "a week always has 7 days", "B": "customers wait different amounts of time",
               "C": "100 divided by 4 is always 25", "D": "a cube always has 8 corners"}),
    40: ("N", {"A": "people sleep different numbers of hours", "B": "one dollar is always 100 cents",
               "C": "people live different distances from school", "D": "people have different numbers of siblings"}),
}


def fin(q):
    return f"So the answer is {q['correctAnswer']}: {key_text(q)}"


def pick(q, kind, ph):
    key = q["correctAnswer"]
    others = [l for l in "ABCD" if l != key]
    if kind == "S":
        steps = [
            RULE_S,
            "Rule out the choices with one fixed answer. "
            + " ".join(f"Choice {l}: {ph[l]}, so the answer is fixed." for l in others),
            f"Choice {key}: {ph[key]}, so the answers vary. It is statistical.",
            fin(q),
        ]
        check = (f"Check: imagine asking 3 different people. Choice {key} would give 3 different answers. "
                 "The other choices would give the same answer to everyone.")
        mist = {l: f"It has one fixed answer: {ph[l]}. A statistical question needs answers that vary." for l in others}
    else:
        steps = [
            RULE_N,
            "Rule out the choices that collect different answers. "
            + " ".join(f"Choice {l}: {ph[l]}, so the answers vary." for l in others),
            f"Choice {key}: {ph[key]}, so there is only one answer. It is NOT statistical.",
            fin(q),
        ]
        check = (f"Check: imagine asking 3 different people. Choice {key} would give the same answer every time. "
                 "The other choices would give different answers.")
        mist = {l: f"This one IS statistical, so it is not the question you want: {ph[l]}, so the answers vary." for l in others}
    return result(steps, check, mist)


def custom(q, n):
    key = q["correctAnswer"]
    f = fin(q)
    C = {
        2: ([
            "A statistical question needs answers that vary.",
            "'How tall am I?' asks about one person, you.",
            "Your height is one number, so there is only one answer.",
        ], "Check: ask it twice, to two different people. Each person would just give their own single height, so the question has one answer for you.",
         {"A": "Height is a fine topic. 'How tall are the students in my class?' IS statistical. The problem here is that it asks about one person.",
          "C": "The length of a question does not decide it. What matters is whether the answers vary.",
          "D": "The word 'I' only matters because it points to one person. What decides it is that there is only one answer."}),
        5: ([
            "Look at the question: 'What are the ages of people at the concert?'",
            "It asks about many people, and different people are different ages.",
            "The answers vary, so it is a statistical question, because different people have different ages.",
        ], "Check: imagine asking 3 people at the concert. You would expect 3 different ages, so the answers vary.",
         {"A": "People are not all the same age, so age does vary from person to person. The question asks about many people.",
          "C": "It asks about all the people at the concert, not one person.",
          "D": "The answer is yes, but the reason is wrong. What makes it statistical is that the answers vary, not that it is about a concert."}),
        7: ([
            "A question is not statistical when it has one fixed answer.",
            "'How many students are in my class today?' has one exact number for that day.",
            "Nobody gets a different answer, so the answer does not vary.",
        ], "Check: ask 3 people to count the class today. They should all get the same single number.",
         {"B": "Students are people, and counts about them can be data. The reason is that this count has one answer.",
          "C": "A question about a class CAN be statistical, for example 'How tall is each student?'. This one is not because it has one answer.",
          "D": "Counting is allowed in statistics. This question is not statistical because the count has one answer."}),
        10: ([
            "Read the question: 'How many leaves are on THIS specific oak tree right now?'",
            "It asks about one tree at one moment.",
            "That gives a single number, so the answer does not vary and it is not statistical.",
        ], "Check: ask 3 people to count the same tree at the same moment. They should all get the same number.",
         {"A": "Trees can be measured. This question is not statistical because it asks about one tree and has one answer.",
          "B": "Leaves can be counted, so the answer is a number. The problem is that it is one number for one tree.",
          "D": "Having many leaves to count does not matter. It still gives one answer."}),
        14: ([
            "'What is my favorite color?' asks about one person, you.",
            "There is only one answer: your own favorite.",
            "The answer does not vary, so it is not statistical.",
        ], "Check: ask yourself twice. You give the same answer, so nothing varies.",
         {"A": "Colors can be data. 'What is each student's favorite color?' is statistical. This question fails because it asks about one person.",
          "C": "Whether favorites change is not the test. This question has one answer because it asks about one person.",
          "D": "The topic does not decide it. What matters is whether the answers vary."}),
        21: ([
            "Jamal asks, 'What are the weights of the puppies in the litter?'",
            "There are several puppies and different puppies have different weights.",
            "The answers vary, so it is statistical because different puppies have different weights.",
        ], "Check: weigh 3 different puppies. You would expect 3 different numbers, so the answers vary.",
         {"A": "Puppies are not all the same weight, so the answers do vary.",
          "C": "Being about pets does not make a question non-statistical. The answers vary here.",
          "D": "The answer is yes, but the reason is wrong. What matters is that the weights vary, not that puppies are cute."}),
        23: ([
            "'What is the population of New York City?' asks for one number.",
            "At any one time the city has one population.",
            "The answer does not vary, so it is not statistical.",
        ], "Check: ask 3 people to look up the population today. They should all find the same number.",
         {"A": "Cities can be counted. The question is not statistical because it has one answer.",
          "B": "Population counts are data. The question is not statistical because the answer is one number.",
          "D": "The size of the city does not matter. The answer is still one number."}),
        26: ([
            "'How old is my dog?' asks about one dog, so it has one answer.",
            "To make answers vary, ask about a group of dogs.",
            "'How old are the dogs at the animal shelter?' asks about many dogs, and different dogs have different ages.",
        ], "Check: ask about 3 different shelter dogs. You expect 3 different ages, so the answers vary.",
         {"A": "This still asks about the same one dog. Months only change the unit, so there is still one answer.",
          "C": "This is still about one dog and has a yes-or-no answer.",
          "D": "A dog has one birth date, so there is still one answer."}),
        28: ([
            "A statistical question collects answers that vary from many people or things.",
            "That list of different answers is called data.",
            "We can study data for patterns, like the most common value or how spread out the values are.",
        ], "Check: a question with one answer gives nothing to study, but a list of varying answers can be studied.",
         {"A": "A statistical question has answers that vary, so it never has just one correct answer.",
          "C": "Statistical questions often use numbers, like counts, times and heights.",
          "D": "It is asked of a group, not one person, so there are many answers to study."}),
        29: ([
            "The question is 'How many hours of TV does each household watch per week?'",
            "Different households watch different amounts of TV.",
            "The answers vary, and that is what makes it statistical.",
        ], "Check: ask 3 households. You expect 3 different numbers of hours.",
         {"A": "The topic does not decide it. Many TV questions have one answer, such as 'What channel is this?'.",
          "B": "If every household had the same answer, the question would NOT be statistical.",
          "D": "The word 'week' only says how long we count. It does not make the answers vary."}),
        30: ([
            "Q1, 'What is the speed of light?', has one fixed answer, so it is NOT statistical.",
            "Q2, 'How fast can each student run a 100-meter dash?', asks each student.",
            "Students run at different speeds, so the answers vary and Q2 IS statistical.",
        ], "Check: Q1 gives the same answer to everyone. Q2 would give a different time from each student.",
         {"A": "This has the labels backwards: Q1 has one fixed answer and Q2 varies.",
          "B": "Q1 is not statistical because it has one fixed answer.",
          "D": "Q2 is statistical because each student runs at a different speed."}),
        32: ([
            "The question asks how many cars passed between 8:00 and 8:05 this morning.",
            "That is one count for one specific time.",
            "There is only one correct number, so the answer does not vary and it is not statistical.",
        ], "Check: ask 3 people who watched all five minutes. They should all say the same number.",
         {"A": "Counts of cars can be data. This one has one answer because it is one count for one time.",
          "C": "The length of time is not the reason. The answer is one number.",
          "D": "The place does not decide it. The answer is one number."}),
        35: ([
            "A statistical question should collect data that varies AND measures screen time.",
            "Choice A only gets a yes or a no and does not measure how much time. Choice B asks for an opinion. Choice D asks for a definition.",
            "Choice C asks each student for hours per day. Students have different amounts, so the answers vary and can be measured.",
        ], "Check: ask 3 students choice C. You expect 3 different numbers of hours.",
         {"A": "A yes or no answer does not tell how much screen time students have.",
          "B": "Whether screen time is bad is an opinion, not data about students.",
          "D": "A definition has one answer and collects no data about students."}),
        37: ([
            "The question asks for the lengths of the earthworms in this garden.",
            "There are many worms and different worms have different lengths.",
            "The answers vary, so it is statistical because the worms have different lengths.",
        ], "Check: measure 3 worms. You would expect 3 different lengths.",
         {"A": "Worms are not all the same length, so the answers vary.",
          "B": "Being about a garden does not make it non-statistical. The answers vary.",
          "D": "The answer is yes, but the reason is wrong. What matters is that the lengths vary, not that worms are animals."}),
        39: ([
            "Q1, 'How much does this bag of apples weigh?', asks about one bag, so it has one answer.",
            "Q2, 'How much does each bag of apples in the store weigh?', asks about many bags.",
            "Different bags weigh different amounts, so Q2 is statistical and Q1 is not.",
        ], "Check: weigh 3 bags for Q2. You expect 3 different weights. For Q1 you just weigh the one bag.",
         {"A": "Having one answer makes Q1 NOT statistical.",
          "C": "Q1 asks about one bag and has one answer, so it is not statistical.",
          "D": "Q2 asks about every bag and the weights vary, so Q2 is statistical."}),
    }
    steps, check, mist = C[n]
    return result(steps + [f], check, mist)


def lesson_81(q):
    n = int(q["id"].split("-q")[1])
    if n in PICK:
        kind, ph = PICK[n]
        return pick(q, kind, ph)
    return custom(q, n)
