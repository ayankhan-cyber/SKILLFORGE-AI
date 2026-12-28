"""Curated content for the first supported subject: Python programming.

Tests are written by people, not generated, so a pass always means something.
Each test is (name, expression, expected value).
"""

SUBJECT = "Python Programming"

TOPICS = {
    "control": {
        "name": "Loops and conditions",
        "keywords": ["loop", "conditional", "control flow", "control structure", "control statement", "if-else",
                     "if else", "while", "iteration", "branching", "decision making"],
        "quiz": [
            {"q": "What does this print?\n\nfor i in range(1, 4):\n    print(i, end=' ')",
             "options": ["1 2 3", "1 2 3 4", "0 1 2 3", "1 4"], "answer": 0},
            {"q": "Which keyword skips the rest of this pass and moves to the next one?",
             "options": ["break", "pass", "continue", "return"], "answer": 2},
        ],
        "project": {
            "title": "Attendance Checker",
            "brief": "A college needs to know who can sit the exam. Turn a list of daily marks into a percentage and a decision.",
            "requirements": [
                "Write attendance(days). days is a list of 'P' (present) and 'A' (absent).",
                "Return a dictionary such as {'percent': 80.0, 'status': 'eligible'}.",
                "Round percent to 1 decimal place.",
                "status is 'eligible' at 75 or above, otherwise 'short'.",
                "An empty list gives 0.0 and 'short'.",
            ],
            "guided": "def attendance(days):\n    # 1. Handle an empty list first\n    # 2. Count the 'P' marks with a loop\n    # 3. Work out the percentage, rounded to 1 decimal\n    # 4. Choose the status and return the dictionary\n    pass\n",
            "open": "def attendance(days):\n    pass\n",
            "tests": [
                ("Eligible student", "attendance(['P','P','P','P','A'])", {"percent": 80.0, "status": "eligible"}),
                ("Short attendance", "attendance(['P','A','A'])", {"percent": 33.3, "status": "short"}),
                ("Exactly 75 percent", "attendance(['P','P','P','A'])", {"percent": 75.0, "status": "eligible"}),
                ("Empty list", "attendance([])", {"percent": 0.0, "status": "short"}),
            ],
            "hints": ["Start with the empty list. Dividing by len(days) fails when there are no days.",
                      "Keep a counter that starts at 0 and goes up by one for each 'P'.",
                      "percent is counter / len(days) * 100. Compare it with >= 75, not > 75."],
            "modify": {
                "task": "The college now marks late arrivals as 'L'. Two late days count as one present day, so each 'L' is worth half. Update attendance(days).",
                "tests": [
                    ("Late counts as half", "attendance(['L','L'])", {"percent": 50.0, "status": "short"}),
                    ("Mixed marks", "attendance(['P','P','L','L'])", {"percent": 75.0, "status": "eligible"}),
                    ("Late with absent", "attendance(['P','L','A'])", {"percent": 50.0, "status": "short"}),
                ],
                "hint": "Your counter can go up by 0.5 as well as by 1."},
            "debug": {
                "task": "longest_streak(days) should return the longest run of 'P' marks in a row. It gives wrong answers. Find and fix the bug.",
                "code": "def longest_streak(days):\n    best = 0\n    current = 0\n    for day in days:\n        if day == 'P':\n            current += 1\n            best = max(best, current)\n    return best\n",
                "tests": [
                    ("Broken streak", "longest_streak(['P','P','A','P'])", 2),
                    ("All present", "longest_streak(['P','P','P'])", 3),
                    ("Best streak at the end", "longest_streak(['P','A','P','P','P'])", 3),
                ],
                "hint": "What should happen to current when the student is absent?"},
            "explain": {
                "question": "Explain how your loop works out the percentage, and why the empty list needs its own check.",
                "rubric": [
                    {"point": "The loop visits each day and counts the present marks", "any": ["count", "add", "increment", "each day", "every day", "go through", "goes through"]},
                    {"point": "The count is divided by the total number of days", "any": ["divid", "len", "total", "out of", "/"]},
                    {"point": "An empty list would cause a division by zero", "any": ["zero", "divide by 0", "division by 0", "/ 0", "/0"]},
                ]},
        },
    },
    "strings": {
        "name": "Strings and text",
        "keywords": ["string", "text processing", "slicing", "character array", "regular expression"],
        "quiz": [
            {"q": "What is 'python'[1:4]?", "options": ["pyt", "yth", "ytho", "thon"], "answer": 1},
            {"q": "What does 'a,b,c'.split(',') return?",
             "options": ["'abc'", "('a', 'b', 'c')", "['a', 'b', 'c']", "['a,b,c']"], "answer": 2},
        ],
        "project": {
            "title": "Message Analyser",
            "brief": "A chat app wants quick facts about every message before it is sent. Build the function that reads the text.",
            "requirements": [
                "Write analyse(message), which returns a dictionary with three keys.",
                "'words' is the number of words, separated by spaces.",
                "'longest' is the longest word. If there is a tie, use the first one.",
                "'mentions' is a list of names that follow an @ sign, without the @.",
                "An empty message gives 0, '' and [].",
            ],
            "guided": "def analyse(message):\n    # 1. Split the message into words\n    # 2. Find the longest word, starting from an empty string\n    # 3. Collect the words that start with '@'\n    # 4. Return the dictionary\n    pass\n",
            "open": "def analyse(message):\n    pass\n",
            "tests": [
                ("Plain message", "analyse('see you tomorrow')", {"words": 3, "longest": "tomorrow", "mentions": []}),
                ("Two mentions", "analyse('hi @asha and @ravi')", {"words": 4, "longest": "@asha", "mentions": ["asha", "ravi"]}),
                ("Extra spaces", "analyse('  hello   world ')", {"words": 2, "longest": "hello", "mentions": []}),
                ("Empty message", "analyse('')", {"words": 0, "longest": "", "mentions": []}),
            ],
            "hints": ["message.split() with nothing in the brackets handles extra spaces for you.",
                      "Keep a variable for the longest word so far. Replace it only when a new word is strictly longer.",
                      "word.startswith('@') finds a mention, and word[1:] removes the first character."],
            "modify": {
                "task": "Add a fourth key, 'hashtags': a list of the words that follow a # sign, without the #. Everything else stays the same, so earlier results gain an empty 'hashtags' list.",
                "replaces_build": True,
                "tests": [
                    ("One hashtag", "analyse('exam over #happy')", {"words": 3, "longest": "#happy", "mentions": [], "hashtags": ["happy"]}),
                    ("No hashtags", "analyse('see you tomorrow')", {"words": 3, "longest": "tomorrow", "mentions": [], "hashtags": []}),
                    ("Both kinds", "analyse('@asha #a #b')", {"words": 3, "longest": "@asha", "mentions": ["asha"], "hashtags": ["a", "b"]}),
                ],
                "hint": "This is almost the same as mentions, with a different first character."},
            "debug": {
                "task": "is_palindrome(text) should ignore spaces and capital letters. It fails on real phrases. Find and fix the bug.",
                "code": "def is_palindrome(text):\n    cleaned = text.lower()\n    cleaned.replace(' ', '')\n    return cleaned == cleaned[::-1]\n",
                "tests": [
                    ("Phrase with spaces", "is_palindrome('nurses run')", True),
                    ("Not a palindrome", "is_palindrome('hello')", False),
                    ("Capitals and spaces", "is_palindrome('Never odd or even')", True),
                ],
                "hint": "Strings never change in place. What happens to the value that replace() returns?"},
            "explain": {
                "question": "Explain how your function finds the words and the mentions. Why does a method like replace() or split() not change the original string?",
                "rubric": [
                    {"point": "The message is split into a list of words", "any": ["split", "separat", "list of words"]},
                    {"point": "Mentions are found by checking the first character", "any": ["startswith", "starts with", "first character", "first letter", "begins with", "[0]"]},
                    {"point": "Strings are immutable, so methods return a new value", "any": ["immutable", "new string", "cannot be changed", "can't be changed", "cannot change", "returns a new", "return a new"]},
                ]},
        },
    },
    "collections": {
        "name": "Lists and dictionaries",
        "keywords": ["list", "dictionar", "tuple", "sets", "collection", "data structure", "array"],
        "quiz": [
            {"q": "stock = {'pen': 3}\n\nWhat does stock.get('book', 0) return?",
             "options": ["None", "3", "0", "It raises KeyError"], "answer": 2},
            {"q": "a = [1, 2]\nb = a\nb.append(3)\n\nWhat is a now?",
             "options": ["[1, 2]", "[1, 2, 3]", "[3]", "[1, 2, [3]]"], "answer": 1},
        ],
        "project": {
            "title": "Library Shelf",
            "brief": "Your college library tracks copies on paper. Build the functions that keep the count correct.",
            "requirements": [
                "The shelf is a dictionary of title to number of copies.",
                "Write add_book(shelf, title, copies). It adds to any copies already there and returns shelf.",
                "Write borrow(shelf, title). It takes one copy away and returns True.",
                "borrow returns False if the title is missing or has no copies left.",
            ],
            "guided": "def add_book(shelf, title, copies):\n    # 1. Find the current count (0 if the title is new)\n    # 2. Store the new count and return shelf\n    pass\n\n\ndef borrow(shelf, title):\n    # 1. Return False if there is no copy to lend\n    # 2. Otherwise take one away and return True\n    pass\n",
            "open": "def add_book(shelf, title, copies):\n    pass\n\n\ndef borrow(shelf, title):\n    pass\n",
            "tests": [
                ("Add a new title", "add_book({}, 'DBMS', 2)", {"DBMS": 2}),
                ("Add more copies", "add_book({'DBMS': 2}, 'DBMS', 3)", {"DBMS": 5}),
                ("Borrow a copy", "(lambda s: [borrow(s, 'OS'), s])({'OS': 1})", [True, {"OS": 0}]),
                ("Nothing to borrow", "[borrow({'OS': 0}, 'OS'), borrow({}, 'AI')]", [False, False]),
            ],
            "hints": ["shelf.get(title, 0) gives the current count, or 0 for a new title.",
                      "In borrow, check the count before you change anything.",
                      "One check covers both cases: if shelf.get(title, 0) is 0, return False."],
            "modify": {
                "task": "The librarian wants a reorder list. Add low_stock(shelf, limit), which returns the titles with limit copies or fewer, in alphabetical order.",
                "tests": [
                    ("Finds low titles", "low_stock({'OS': 1, 'AI': 0, 'DBMS': 9}, 1)", ["AI", "OS"]),
                    ("Nothing is low", "low_stock({'OS': 5}, 1)", []),
                    ("Empty shelf", "low_stock({}, 3)", []),
                ],
                "hint": "Loop over shelf.items() and collect the titles, then use sorted()."},
            "debug": {
                "task": "group_by_genre(books) gets (title, genre) pairs and should return each genre with all its titles. Titles go missing. Find and fix the bug.",
                "code": "def group_by_genre(books):\n    groups = {}\n    for title, genre in books:\n        groups[genre] = []\n        groups[genre].append(title)\n    return groups\n",
                "tests": [
                    ("Two in one genre", "group_by_genre([('A','x'),('B','x')])", {"x": ["A", "B"]}),
                    ("Two genres", "group_by_genre([('A','x'),('B','y')])", {"x": ["A"], "y": ["B"]}),
                    ("Mixed order", "group_by_genre([('A','x'),('B','y'),('C','x')])", {"x": ["A", "C"], "y": ["B"]}),
                ],
                "hint": "How often is the empty list created for the same genre?"},
            "explain": {
                "question": "Why is a dictionary a better choice than a list for this shelf? Explain how borrow() avoids a crash or a negative count.",
                "rubric": [
                    {"point": "A dictionary finds a title directly by its key", "any": ["key", "look up", "lookup", "directly", "faster", "fast", "o(1)"]},
                    {"point": "borrow checks the count before changing it", "any": ["check", "before", "if ", "condition"]},
                    {"point": "A missing title is handled with a default or membership test", "any": ["get(", ".get", "default", "missing", "not in", "keyerror", "doesn't exist", "does not exist"]},
                ]},
        },
    },
    "functions": {
        "name": "Functions and recursion",
        "keywords": ["function", "recursion", "recursive", "parameter", "argument", "scope", "modular"],
        "quiz": [
            {"q": "What does a function return if it has no return statement?",
             "options": ["0", "None", "False", "An error"], "answer": 1},
            {"q": "What must every recursive function have so that it stops?",
             "options": ["A loop", "A global variable", "A base case", "Two parameters"], "answer": 2},
        ],
        "project": {
            "title": "Folder Size Calculator",
            "brief": "A laptop is full and nobody knows which folder is to blame. Folders contain folders, so this needs recursion.",
            "requirements": [
                "A folder is a dictionary. A number is a file size. Another dictionary is a sub-folder.",
                "Write total_size(folder), which adds every file at every depth.",
                "Write count_files(folder), which counts every file at every depth.",
                "An empty folder gives 0 for both.",
            ],
            "guided": "def total_size(folder):\n    total = 0\n    for item in folder.values():\n        # If item is a dictionary, call total_size again\n        # Otherwise add the file size\n        pass\n    return total\n\n\ndef count_files(folder):\n    # Same idea, but add 1 for each file\n    pass\n",
            "open": "def total_size(folder):\n    pass\n\n\ndef count_files(folder):\n    pass\n",
            "tests": [
                ("Flat folder", "total_size({'a.txt': 10, 'b.txt': 5})", 15),
                ("Nested folders", "total_size({'a': 1, 'x': {'b': 2, 'y': {'c': 3}}})", 6),
                ("Count nested files", "count_files({'a': 1, 'x': {'b': 2, 'y': {'c': 3}}})", 3),
                ("Empty folders", "[total_size({}), count_files({'x': {}})]", [0, 0]),
            ],
            "hints": ["isinstance(item, dict) tells you whether an item is a sub-folder.",
                      "Let the function call itself on the sub-folder and add what it returns.",
                      "count_files has the same shape as total_size. Only the amount you add for a file changes."],
            "modify": {
                "task": "Now find the culprit. Add largest_file(folder), which returns the size of the biggest file at any depth, or 0 if there are no files.",
                "tests": [
                    ("Biggest is nested", "largest_file({'a': 4, 'x': {'b': 9}})", 9),
                    ("Biggest is at the top", "largest_file({'a': 40, 'x': {'b': 9}})", 40),
                    ("No files", "largest_file({'x': {}})", 0),
                ],
                "hint": "Compare the best so far with the result of calling largest_file on each sub-folder."},
            "debug": {
                "task": "sum_digits(n) should add the digits of a positive whole number. It crashes. Find and fix the bug.",
                "code": "def sum_digits(n):\n    return n % 10 + sum_digits(n // 10)\n",
                "tests": [
                    ("Three digits", "sum_digits(123)", 6),
                    ("One digit", "sum_digits(7)", 7),
                    ("Contains zeros", "sum_digits(1002)", 3),
                ],
                "hint": "When does this function ever stop calling itself?"},
            "explain": {
                "question": "Trace what total_size does with {'a': 1, 'x': {'b': 2}}. What stops the recursion?",
                "rubric": [
                    {"point": "The function calls itself on the sub-folder", "any": ["calls itself", "call itself", "recurs", "again", "total_size(x", "sub-folder", "subfolder"]},
                    {"point": "The inner result is added to the outer total", "any": ["add", "sum", "return", "total", "+"]},
                    {"point": "It stops when a folder has no more sub-folders", "any": ["base case", "no more", "no sub", "only files", "stops", "empty", "not a dict", "is a number"]},
                ]},
        },
    },
    "errors": {
        "name": "Errors and validation",
        "keywords": ["exception", "error handling", "try-except", "validation", "raise", "debugging"],
        "quiz": [
            {"q": "Which error does int('ten') raise?",
             "options": ["TypeError", "ValueError", "NameError", "SyntaxError"], "answer": 1},
            {"q": "When does a finally block run?",
             "options": ["Only after an error", "Only if there is no error", "Always", "Never by default"], "answer": 2},
        ],
        "project": {
            "title": "Bill Splitter",
            "brief": "Friends type strange things into a bill-splitting app. Build the part that never crashes and never gives a silly answer.",
            "requirements": [
                "Write read_amount(text). It returns the number as a float, or None if text is not a number.",
                "Write split_bill(total, people). It returns each share, rounded to 2 decimals.",
                "split_bill raises ValueError if people is less than 1.",
                "split_bill raises ValueError if total is negative.",
            ],
            "guided": "def read_amount(text):\n    try:\n        # Convert text to a float and return it\n        pass\n    except ValueError:\n        # Not a number\n        pass\n\n\ndef split_bill(total, people):\n    # 1. Raise ValueError for values that make no sense\n    # 2. Return the rounded share\n    pass\n",
            "open": "def read_amount(text):\n    pass\n\n\ndef split_bill(total, people):\n    pass\n",
            "tests": [
                ("Reads a number", "read_amount('249.50')", 249.5),
                ("Rejects words", "read_amount('lots')", None),
                ("Splits evenly", "split_bill(100, 3)", 33.33),
                ("Rejects bad values", "[raises(lambda: split_bill(100, 0), ValueError), raises(lambda: split_bill(-5, 2), ValueError)]", [True, True]),
            ],
            "hints": ["float(text) raises ValueError when text is not a number. Catch exactly that error.",
                      "Check the inputs at the top: if people < 1: raise ValueError('...').",
                      "Use round(total / people, 2) for the share."],
            "modify": {
                "task": "Add tips. split_bill(total, people, tip_percent=0) adds the tip before splitting. A negative tip raises ValueError. Calls without a tip must still work.",
                "tests": [
                    ("Adds a tip", "split_bill(200, 2, 10)", 110.0),
                    ("Tip is optional", "split_bill(200, 2)", 100.0),
                    ("Rejects a negative tip", "raises(lambda: split_bill(200, 2, -1), ValueError)", True),
                ],
                "hint": "Give the new parameter a default value, then use total * (1 + tip_percent / 100)."},
            "debug": {
                "task": "safe_average(values) should skip text that is not a number and average the rest, or return 0 if nothing is left. It gives wrong averages. Find and fix the bug.",
                "code": "def safe_average(values):\n    total = 0\n    count = 0\n    for value in values:\n        count += 1\n        try:\n            total += float(value)\n        except ValueError:\n            pass\n    return total / count if count else 0\n",
                "tests": [
                    ("Skips bad text", "safe_average(['10', 'oops', '20'])", 15.0),
                    ("All good values", "safe_average(['1', '3'])", 2.0),
                    ("Nothing usable", "safe_average(['x'])", 0),
                ],
                "hint": "Which values are being counted, and which are being added?"},
            "explain": {
                "question": "Why does split_bill raise an error while read_amount returns None? Why is a bare except a bad idea?",
                "rubric": [
                    {"point": "Raising stops the caller from using a value that makes no sense", "any": ["invalid", "stop", "wrong value", "bad value", "make no sense", "makes no sense", "caller", "programmer", "not allowed"]},
                    {"point": "None signals expected bad user input that can be asked for again", "any": ["none", "user input", "typed", "ask again", "try again", "expected"]},
                    {"point": "A bare except hides unrelated bugs", "any": ["hide", "hides", "every error", "all errors", "any error", "other errors", "other bugs", "unrelated", "specific"]},
                ]},
        },
    },
    "oop": {
        "name": "Classes and objects",
        "keywords": ["classes", "object", "object-oriented", "object oriented", "oop", "inheritance", "encapsulation", "polymorphism"],
        "quiz": [
            {"q": "What does self refer to inside a method?",
             "options": ["The class", "The object the method was called on", "The parent class", "The module"], "answer": 1},
            {"q": "When does __init__ run?",
             "options": ["When the file is imported", "When an object is created", "When an object is deleted", "Only if you call it"], "answer": 1},
        ],
        "project": {
            "title": "Student Wallet",
            "brief": "The campus canteen is going cashless. Build the wallet object that every student will have.",
            "requirements": [
                "Write a class Wallet with Wallet(owner). It stores owner, and balance starts at 0.",
                "deposit(amount) adds money. It raises ValueError if amount is 0 or less.",
                "pay(amount) takes money away and returns True.",
                "pay returns False, and changes nothing, if the balance is too low.",
            ],
            "guided": "class Wallet:\n    def __init__(self, owner):\n        # Store the owner and a starting balance of 0\n        pass\n\n    def deposit(self, amount):\n        # Reject amounts of 0 or less, then add\n        pass\n\n    def pay(self, amount):\n        # Return False if there is not enough money\n        pass\n",
            "open": "class Wallet:\n    pass\n",
            "tests": [
                ("Starts empty", "(lambda w: [w.owner, w.balance])(Wallet('Asha'))", ["Asha", 0]),
                ("Deposit and pay", "(lambda w: [w.deposit(100), w.pay(30), w.balance][1:])(Wallet('Asha'))", [True, 70]),
                ("Not enough money", "(lambda w: [w.pay(5), w.balance])(Wallet('Asha'))", [False, 0]),
                ("Rejects bad deposits and keeps wallets separate", "(lambda a, b: [raises(lambda: a.deposit(0), ValueError), a.deposit(10), b.balance][::2])(Wallet('A'), Wallet('B'))", [True, 0]),
            ],
            "hints": ["Set self.owner and self.balance inside __init__ so each object has its own values.",
                      "Use raise ValueError('...') in deposit before you change the balance.",
                      "In pay, compare amount with self.balance first, and return False early."],
            "modify": {
                "task": "Students want a statement. Add history(), which returns a list such as [['deposit', 100], ['pay', 30]], oldest first. Failed payments are not recorded.",
                "tests": [
                    ("Records both kinds", "(lambda w: [w.deposit(100), w.pay(30), w.history()][-1])(Wallet('A'))", [["deposit", 100], ["pay", 30]]),
                    ("Skips failed payments", "(lambda w: [w.pay(30), w.history()][-1])(Wallet('A'))", []),
                    ("Separate statements", "(lambda a, b: [a.deposit(5), b.history()][-1])(Wallet('A'), Wallet('B'))", []),
                ],
                "hint": "Create an empty list in __init__ under a different name from the method, such as self.records."},
            "debug": {
                "task": "Every Cart shows items from other people's carts. Find and fix the bug.",
                "code": "class Cart:\n    items = []\n\n    def add(self, item):\n        self.items.append(item)\n        return self.items\n",
                "tests": [
                    ("Carts are separate", "(lambda a, b: [a.add('tea'), b.add('samosa')][1])(Cart(), Cart())", ["samosa"]),
                    ("One cart keeps its items", "(lambda c: [c.add('tea'), c.add('rice')][1])(Cart())", ["tea", "rice"]),
                    ("New cart is empty", "(lambda a, b: [a.add('tea'), b.items][1])(Cart(), Cart())", []),
                ],
                "hint": "Is items created once for the class, or once for each object?"},
            "explain": {
                "question": "What is the difference between the Wallet class and a wallet object? Why should balance be set in __init__ with self?",
                "rubric": [
                    {"point": "A class is a blueprint and an object is made from it", "any": ["blueprint", "template", "instance", "design", "plan", "created from", "made from"]},
                    {"point": "self stores data on that one object", "any": ["self", "own", "each object", "each wallet", "that object"]},
                    {"point": "Data on the class would be shared by every object", "any": ["shared", "share", "same for all", "separate", "independent", "all objects", "every object", "every wallet"]},
                ]},
        },
    },
}
