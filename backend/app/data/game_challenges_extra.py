"""Four extra logic games: Pattern Cracker, Big-O Duel, Output Oracle, Threat Hunter (cybersecurity).
They reuse the existing evaluation engine (multiple choice / typed answer) plus a line+type check for Threat Hunter."""

GAME_TYPES_META_EXTRA = [
    {"game_type": "pattern_cracker", "name": "Pattern Cracker", "tagline": "Crack the sequence, find the next term",
     "description": "Number, letter and binary sequences that train the logical reasoning used in aptitude rounds and algorithm design.",
     "mechanic": "Pick the next element; speed bonus and hints for tough patterns", "recommended_minutes": 4},
    {"game_type": "complexity_duel", "name": "Big-O Duel", "tagline": "Judge the code's time complexity",
     "description": "Read short loops and recursive functions and decide their Big-O. Builds the instinct interviewers test for.",
     "mechanic": "Code snippet duel with streak scoring and explanations", "recommended_minutes": 5},
    {"game_type": "output_oracle", "name": "Output Oracle", "tagline": "Predict exactly what the code prints",
     "description": "Trace tricky Python snippets in your head (mutability, slicing, defaults) and type the exact output.",
     "mechanic": "Type the output; instant verification and walkthrough", "recommended_minutes": 5},
    {"game_type": "threat_hunter", "name": "Threat Hunter", "tagline": "Spot the vulnerability like a security engineer",
     "description": "Inspect code, click the vulnerable line and name the weakness (SQLi, XSS, command injection, IDOR...). Cybersecurity practice.",
     "mechanic": "Line-level inspection + vulnerability classification", "recommended_minutes": 6},
]

_OPTS = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n^2)", "O(2^n)"]


def _mc(key, gt, subject, topic, sub, diff, obj, xp, lvl, prompt, options, correct, hint, expl, extra=None):
    payload = {"prompt": prompt, "options": options}
    payload.update(extra or {})
    return {"challenge_key": key, "game_type": gt, "subject": subject, "topic": topic, "subtopic": sub, "difficulty": diff,
            "learning_objective": obj, "xp_reward": xp, "level_number": lvl, "payload": payload,
            "solution": {"correct_index": correct}, "hint": hint, "explanation": expl}


def _pc(i, diff, lvl, seq, options, correct, hint, expl):
    return _mc(f"pc-{i}", "pattern_cracker", "Logical Reasoning", "Number & Letter Patterns", "Sequence completion", diff,
               "Identify the rule behind a sequence.", 20 if diff == "Easy" else 30 if diff == "Medium" else 40, lvl,
               f"What comes next?  {seq}", options, correct, hint, expl)


def _cd(i, diff, lvl, code, correct, hint, expl):
    opts = ["O(1)", "O(log n)", "O(n)", "O(n^2)"]
    if _OPTS[correct] not in opts:
        opts[3] = _OPTS[correct]
    corr = opts.index(_OPTS[correct])
    return _mc(f"cd-{i}", "complexity_duel", "Data Structures & Algorithms", "Time Complexity", "Big-O analysis", diff,
               "Estimate time complexity from code structure.", 25 if diff == "Easy" else 35, lvl,
               "What is the time complexity of this code?", opts, corr, hint, expl, {"code": code})


def _oo(i, diff, lvl, code, answers, hint, expl):
    return {"challenge_key": f"oo-{i}", "game_type": "output_oracle", "subject": "Python Programming", "topic": "Code Tracing",
            "subtopic": "Predict the output", "difficulty": diff, "learning_objective": "Trace Python semantics precisely.",
            "xp_reward": 25 if diff == "Easy" else 35, "level_number": lvl,
            "payload": {"prompt": "What does this program print? Type the exact output.", "code": code},
            "solution": {"accepted_answers": answers}, "hint": hint, "explanation": expl}


def _th(i, diff, lvl, title, lang, scenario, lines, vuln_line, options, correct, hint, expl):
    return {"challenge_key": f"th-{i}", "game_type": "threat_hunter", "subject": "Cybersecurity", "topic": "Secure Coding",
            "subtopic": title, "difficulty": diff, "learning_objective": "Recognise common vulnerability patterns in code.",
            "xp_reward": 35 if diff != "Hard" else 45, "level_number": lvl,
            "payload": {"title": title, "language": lang, "scenario": scenario, "code_lines": lines, "vuln_options": options},
            "solution": {"vuln_line": vuln_line, "correct_index": correct}, "hint": hint, "explanation": expl}


GAME_CHALLENGES_EXTRA = [
    _pc(1, "Easy", 1, "2, 4, 8, 16, ?", ["24", "30", "32", "36"], 2, "Each term is multiplied by the same number.", "Doubling: 16 x 2 = 32."),
    _pc(2, "Easy", 1, "1, 1, 2, 3, 5, 8, ?", ["11", "12", "13", "14"], 2, "Add the previous two terms.", "Fibonacci: 5 + 8 = 13."),
    _pc(3, "Medium", 2, "3, 6, 11, 18, 27, ?", ["36", "38", "40", "42"], 1, "Look at the differences between terms.", "Differences 3,5,7,9 -> next 11, so 27 + 11 = 38."),
    _pc(4, "Medium", 2, "2, 6, 12, 20, 30, ?", ["40", "42", "44", "48"], 1, "Think n x (n + 1).", "1x2, 2x3, 3x4, 4x5, 5x6, 6x7 = 42."),
    _pc(5, "Medium", 2, "1, 10, 11, 100, 101, ?", ["102", "110", "111", "1000"], 1, "These are numbers written in binary.", "Binary counting: 1,10,11,100,101,110."),
    _pc(6, "Medium", 3, "A1, C3, E5, G7, ?", ["H8", "I9", "J10", "I8"], 1, "Letters skip one; numbers add two.", "A,C,E,G,I and 1,3,5,7,9 -> I9."),
    _pc(7, "Hard", 3, "AZ, BY, CX, DW, ?", ["EV", "EU", "FV", "DV"], 0, "One letter moves forward, the other backward.", "First letters A,B,C,D,E; second Z,Y,X,W,V -> EV."),
    _pc(8, "Hard", 3, "1, 3, 7, 15, 31, ?", ["47", "62", "63", "64"], 2, "Each term is double the previous plus one.", "2^n - 1: 63."),
    _cd(1, "Easy", 1, "for i in range(n):\n    print(i)", 2, "One loop that runs n times.", "A single pass over n items is linear: O(n)."),
    _cd(2, "Easy", 1, "x = arr[0]\nreturn x * 2", 0, "No loops at all.", "Constant work regardless of input size: O(1)."),
    _cd(3, "Medium", 2, "for i in range(n):\n    for j in range(n):\n        count += 1", 4, "Loop inside a loop.", "n x n iterations: O(n^2)."),
    _cd(4, "Medium", 2, "while n > 1:\n    n = n // 2", 1, "The input is halved every step.", "Halving repeatedly takes log2(n) steps: O(log n)."),
    _cd(5, "Medium", 2, "for i in range(n):\n    for j in range(i, n):\n        work()", 4, "Count the total iterations: n + (n-1) + ... + 1.", "That sum is n(n+1)/2 which grows as O(n^2)."),
    _cd(6, "Medium", 3, "for i in range(n):\n    pass\nfor j in range(n):\n    pass", 2, "Loops run one after another, not nested.", "n + n = 2n, which is O(n)."),
    _cd(7, "Hard", 3, "def fib(n):\n    if n < 2: return n\n    return fib(n-1) + fib(n-2)", 5, "Each call spawns two more calls.", "Naive Fibonacci doubles work each level: O(2^n)."),
    _cd(8, "Hard", 3, "def merge_sort(a):\n    # split in half, sort halves, merge\n    ...", 3, "log n levels of splitting, n work per level.", "Merge sort is O(n log n)."),
    _oo(1, "Easy", 1, "print(len(set([1, 2, 2, 3, 3, 3])))", ["3"], "A set keeps unique values only.", "Unique values are 1, 2, 3 so the length is 3."),
    _oo(2, "Easy", 1, "x = [1, 2, 3]\ny = x\ny.append(4)\nprint(len(x))", ["4"], "y and x point to the same list.", "Assignment copies the reference, not the list, so x also sees 4 items."),
    _oo(3, "Easy", 1, "print('abc'[::-1])", ["cba"], "Slice step -1 reverses.", "[::-1] walks backward through the string."),
    _oo(4, "Easy", 1, "print(10 // 3, 10 % 3)", ["3 1"], "// is floor division, % is remainder.", "10 = 3 x 3 + 1 -> prints 3 1."),
    _oo(5, "Medium", 2, "print(bool([]), bool([0]))", ["False True"], "Empty containers are falsy; a non-empty list is truthy even if it holds 0.", "[] is falsy, [0] has one element so truthy."),
    _oo(6, "Medium", 2, "print(sum(i * i for i in range(4)))", ["14"], "range(4) is 0,1,2,3.", "0 + 1 + 4 + 9 = 14."),
    _oo(7, "Medium", 2, "d = {'a': 1}\nd.setdefault('b', 2)\nprint(sorted(d))", ["['a', 'b']", "['a','b']"], "setdefault adds the key when missing.", "Keys a and b exist; sorted returns a list of keys."),
    _oo(8, "Hard", 3, "def f(a, b=[]):\n    b.append(a)\n    return b\nf(1)\nprint(f(2))", ["[1, 2]", "[1,2]"], "Default arguments are created once.", "The same default list is reused, so the second call returns [1, 2]."),
    _th(1, "Easy", 1, "Login query", "python", "A login handler builds its database query from user input.",
        ["def login(db, username, password):", "    # username and password come from the request form", "    query = f\"SELECT * FROM users WHERE name = '{username}' AND pw = '{password}'\"", "    return db.execute(query).fetchone()"],
        3, ["SQL Injection", "Cross-Site Scripting (XSS)", "Hard-coded Secret", "Insecure Deserialization"], 0,
        "Where does user input flow into a query string?", "String-formatting input into SQL lets attackers change the query. Use parameterised queries."),
    _th(2, "Easy", 1, "Greeting page", "python (Flask)", "A page greets the visitor by the name in the URL.",
        ["@app.route('/hello')", "def hello():", "    name = request.args.get('name', '')", "    return f\"<h1>Hello {name}</h1>\""],
        4, ["SQL Injection", "Cross-Site Scripting (XSS)", "Path Traversal", "Weak Hashing"], 1,
        "User input is placed straight into HTML.", "Unescaped input in HTML runs attacker scripts in victims' browsers. Escape output or use templates with autoescape."),
    _th(3, "Easy", 1, "Payment config", "python", "A service talks to a payment API. (The key below is fake.)",
        ["import requests", "API_KEY = 'sk_live_FAKE_1234567890'", "def charge(amount):", "    return requests.post(URL, headers={'Authorization': API_KEY}, json={'amount': amount})"],
        2, ["Command Injection", "Hard-coded Secret", "IDOR", "Open Redirect"], 1,
        "Look for secrets stored in source code.", "Secrets in code leak through repos. Load them from environment variables or a secrets manager and rotate exposed keys."),
    _th(4, "Medium", 2, "Network ping tool", "python", "An admin page lets staff ping a host.",
        ["import os", "def ping(host):", "    # host comes from a text box", "    os.system('ping -c 1 ' + host)"],
        4, ["Path Traversal", "Command Injection", "Weak Hashing", "XSS"], 1,
        "A string typed by a user is passed to the operating system shell.", "Input like '8.8.8.8; cat /etc/passwd' runs extra commands. Avoid the shell or pass an argument list with strict validation."),
    _th(5, "Medium", 2, "File download", "python", "Users download their uploaded files by name.",
        ["from flask import send_file", "@app.route('/download')", "def download():", "    filename = request.args['file']", "    return send_file('/var/uploads/' + filename)"],
        5, ["Path Traversal", "SQL Injection", "CSRF", "Hard-coded Secret"], 0,
        "What if the file name contains ../ ?", "'../../etc/passwd' escapes the upload folder. Resolve the path and verify it stays inside the base directory."),
    _th(6, "Medium", 2, "Password storage", "python", "New user passwords are stored.",
        ["import hashlib", "def register(db, user, password):", "    digest = hashlib.md5(password.encode()).hexdigest()", "    db.save(user, digest)"],
        3, ["Weak Password Hashing", "Command Injection", "XSS", "Open Redirect"], 0,
        "MD5 is fast and unsalted here.", "Fast unsalted hashes are cracked quickly. Use bcrypt, scrypt or Argon2 with a unique salt."),
    _th(7, "Hard", 3, "Session loader", "python", "The app restores a saved session sent by the browser.",
        ["import pickle", "def load_session(request):", "    data = request.cookies['session']", "    return pickle.loads(base64.b64decode(data))"],
        4, ["Insecure Deserialization", "SQL Injection", "Weak Hashing", "CSRF"], 0,
        "Untrusted bytes are turned into objects.", "Unpickling attacker-controlled data can execute code. Use signed JSON sessions instead."),
    _th(8, "Hard", 3, "Invoice viewer", "python", "Any logged-in user can open an invoice by its number.",
        ["@app.route('/invoice/<int:invoice_id>')", "@login_required", "def invoice(invoice_id):", "    inv = db.get(Invoice, invoice_id)", "    return render(inv)"],
        4, ["SQL Injection", "Command Injection", "Broken Access Control (IDOR)", "Weak Hashing"], 2,
        "Logged in does not mean allowed to see this record.", "The code never checks that the invoice belongs to the current user, so changing the ID exposes other people's data."),
]
