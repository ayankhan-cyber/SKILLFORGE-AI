"""Reference answers. They prove that every challenge can be solved."""

SOLUTIONS = {
    "control": {
        "build": "def attendance(days):\n    if not days:\n        return {'percent': 0.0, 'status': 'short'}\n    n = 0\n    for d in days:\n        if d == 'P':\n            n += 1\n    p = round(n / len(days) * 100, 1)\n    return {'percent': p, 'status': 'eligible' if p >= 75 else 'short'}\n",
        "modify": "def attendance(days):\n    if not days:\n        return {'percent': 0.0, 'status': 'short'}\n    n = 0\n    for d in days:\n        if d == 'P':\n            n += 1\n        elif d == 'L':\n            n += 0.5\n    p = round(n / len(days) * 100, 1)\n    return {'percent': p, 'status': 'eligible' if p >= 75 else 'short'}\n",
        "debug": "def longest_streak(days):\n    best = current = 0\n    for day in days:\n        current = current + 1 if day == 'P' else 0\n        best = max(best, current)\n    return best\n",
        "explain": "The loop visits each day and adds one to a counter for a present mark. I divide the counter by the total number of days. With an empty list that would divide by zero.",
    },
    "strings": {
        "build": "def analyse(message):\n    words = message.split()\n    return {'words': len(words), 'longest': max(words, key=len, default=''), 'mentions': [w[1:] for w in words if w.startswith('@')]}\n",
        "modify": "def analyse(message):\n    words = message.split()\n    return {'words': len(words), 'longest': max(words, key=len, default=''), 'mentions': [w[1:] for w in words if w.startswith('@')], 'hashtags': [w[1:] for w in words if w.startswith('#')]}\n",
        "debug": "def is_palindrome(text):\n    cleaned = text.lower().replace(' ', '')\n    return cleaned == cleaned[::-1]\n",
        "explain": "I split the message into a list, then check whether the first character is an @ sign. Strings are immutable, so replace returns a new string and leaves the original alone.",
    },
    "collections": {
        "build": "def add_book(shelf, title, copies):\n    shelf[title] = shelf.get(title, 0) + copies\n    return shelf\n\ndef borrow(shelf, title):\n    if shelf.get(title, 0) <= 0:\n        return False\n    shelf[title] -= 1\n    return True\n",
        "modify": "def add_book(shelf, title, copies):\n    shelf[title] = shelf.get(title, 0) + copies\n    return shelf\n\ndef borrow(shelf, title):\n    if shelf.get(title, 0) <= 0:\n        return False\n    shelf[title] -= 1\n    return True\n\ndef low_stock(shelf, limit):\n    return sorted(t for t, c in shelf.items() if c <= limit)\n",
        "debug": "def group_by_genre(books):\n    groups = {}\n    for title, genre in books:\n        groups.setdefault(genre, []).append(title)\n    return groups\n",
        "explain": "A dictionary finds a title directly by its key instead of searching a whole list. borrow checks the count before it changes anything, and get gives a default for a missing title.",
    },
    "functions": {
        "build": "def total_size(folder):\n    return sum(total_size(i) if isinstance(i, dict) else i for i in folder.values())\n\ndef count_files(folder):\n    return sum(count_files(i) if isinstance(i, dict) else 1 for i in folder.values())\n",
        "modify": "def total_size(folder):\n    return sum(total_size(i) if isinstance(i, dict) else i for i in folder.values())\n\ndef count_files(folder):\n    return sum(count_files(i) if isinstance(i, dict) else 1 for i in folder.values())\n\ndef largest_file(folder):\n    return max((largest_file(i) if isinstance(i, dict) else i for i in folder.values()), default=0)\n",
        "debug": "def sum_digits(n):\n    if n < 10:\n        return n\n    return n % 10 + sum_digits(n // 10)\n",
        "explain": "It adds 1 for the file a, then calls itself on the sub-folder x, which returns 2, and adds that to get 3. It stops when a folder has only files, which is the base case.",
    },
    "errors": {
        "build": "def read_amount(text):\n    try:\n        return float(text)\n    except ValueError:\n        return None\n\ndef split_bill(total, people):\n    if people < 1 or total < 0:\n        raise ValueError('bad bill')\n    return round(total / people, 2)\n",
        "modify": "def read_amount(text):\n    try:\n        return float(text)\n    except ValueError:\n        return None\n\ndef split_bill(total, people, tip_percent=0):\n    if people < 1 or total < 0 or tip_percent < 0:\n        raise ValueError('bad bill')\n    return round(total * (1 + tip_percent / 100) / people, 2)\n",
        "debug": "def safe_average(values):\n    good = []\n    for value in values:\n        try:\n            good.append(float(value))\n        except ValueError:\n            pass\n    return sum(good) / len(good) if good else 0\n",
        "explain": "Raising an error stops the caller from using an invalid share. Bad typing is expected user input, so None lets the app ask again. A bare except would hide other bugs too.",
    },
    "oop": {
        "build": "class Wallet:\n    def __init__(self, owner):\n        self.owner = owner\n        self.balance = 0\n\n    def deposit(self, amount):\n        if amount <= 0:\n            raise ValueError('bad amount')\n        self.balance += amount\n\n    def pay(self, amount):\n        if amount > self.balance:\n            return False\n        self.balance -= amount\n        return True\n",
        "modify": "class Wallet:\n    def __init__(self, owner):\n        self.owner = owner\n        self.balance = 0\n        self._records = []\n\n    def deposit(self, amount):\n        if amount <= 0:\n            raise ValueError('bad amount')\n        self.balance += amount\n        self._records.append(['deposit', amount])\n\n    def pay(self, amount):\n        if amount > self.balance:\n            return False\n        self.balance -= amount\n        self._records.append(['pay', amount])\n        return True\n\n    def history(self):\n        return self._records\n",
        "debug": "class Cart:\n    def __init__(self):\n        self.items = []\n\n    def add(self, item):\n        self.items.append(item)\n        return self.items\n",
        "explain": "The class is a blueprint and an object is made from it. Using self gives each wallet its own balance. If balance were on the class it could be shared by every wallet.",
    },
}
