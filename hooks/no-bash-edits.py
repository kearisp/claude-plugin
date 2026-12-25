#!/usr/bin/env python3
"""PreToolUse hook for Bash: blocks editing files through the shell.

Claude must use the Edit / Write tools instead. Writes to /tmp and /dev are allowed,
and so are command outputs (`npm test > log.txt`), cp/mv, formatters and generators.
If the command cannot be parsed, it is let through.
"""
import json
import os
import re
import shlex
import sys

INTERPRETER = re.compile(r"^(python[\d.]*|node|bun|deno|perl|ruby|php)$")
CODE_FLAG = re.compile(r"^(-[a-zA-Z0-9]*[cerpE]|--eval|--print)$")
HEREDOC = re.compile(
    r"(?<!<)<<-?[ \t]*(['\"]?)(\w+)\1([^\n]*)\n(.*?)^[ \t]*\2\b", re.S | re.M
)
# Calls that write a file. Group "path" is the target when it is a plain string literal.
LITERAL = r"\s*(?:[rbf]?(?P<q>['\"])(?P<path>[^'\"]*)(?P=q))?"
WRITES = [
    re.compile(r"\bopen\(" + LITERAL + r"[^\n]*?,\s*(?:mode\s*=\s*)?['\"](?:[wax]|r\+|rb\+)[bt+]*['\"]"),
    re.compile(r"\bPath\(" + LITERAL + r"\s*\)\.write_(?:text|bytes)\("),
    re.compile(r"\.write_(?:text|bytes)\((?P<path>)"),
    re.compile(r"\b(?:writeFile|appendFile)(?:Sync)?\(" + LITERAL),
    re.compile(r"\bBun\.write\(" + LITERAL),
    re.compile(r"\bfile_put_contents\(" + LITERAL),
    re.compile(r"\bFile\.write\(" + LITERAL),
]


def is_temp(path, cwd):
    path = os.path.normpath(os.path.join(cwd, os.path.expanduser(path)))
    return path.startswith(("/tmp/", "/dev/", "/var/tmp/"))


def code_writes(code, cwd):
    # Path("/tmp/x").write_text(...) must not be caught again by the generic pattern.
    for pattern in WRITES:
        for match in pattern.finditer(code):
            path = match.group("path")
            if not (path and is_temp(path, cwd)):
                return True
        if "Path" in pattern.pattern:
            code = pattern.sub("", code)
    return False


def segments(command):
    """Split into simple commands; quoted text stays a single token."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    result = [[]]
    for token in lexer:
        if token and set(token) <= set("();|&\n"):
            result.append([])
        else:
            result[-1].append(token)
    return [s for s in result if s]


def check(command, cwd):
    command = command.replace("\\\n", " ")
    bodies = []

    def cut(match):
        line_start = command.rfind("\n", 0, match.start()) + 1
        line = command[line_start:match.start()] + match.group(3)
        bodies.append((line, match.group(4)))
        return "<<HEREDOC" + match.group(3) + "\n"

    stripped = HEREDOC.sub(cut, command)

    for line, body in bodies:
        words = [os.path.basename(w) for w in re.split(r"[\s;|&()]+", line)]
        if any(INTERPRETER.match(w) for w in words) and code_writes(body, cwd):
            return "a script that writes files"

    variables = {}
    text_source = False  # the previous command produced literal text (echo/printf/heredoc)
    for tokens in segments(stripped):
        tokens = [
            re.sub(r"\$\{?(\w+)\}?", lambda m: variables.get(m.group(1), m.group(0)), t)
            for t in tokens
        ]
        while tokens and re.match(r"^\w+=", tokens[0]):
            name, value = tokens.pop(0).split("=", 1)
            variables[name] = value
        if not tokens:
            continue
        names = [os.path.basename(t) for t in tokens]
        head = names[1] if names[0] == "sudo" and len(names) > 1 else names[0]

        if head == "cd" and len(tokens) > 1:
            cwd = os.path.join(cwd, os.path.expanduser(tokens[1]))
            continue

        # sed -i / perl -i
        for tool, flag in (("sed", r"^(-[nErsz]*i|--in-place)"), ("perl", r"^-[pnlae0-7]*i")):
            if tool in names:
                rest = tokens[names.index(tool) + 1:]
                if any(re.match(flag, t) for t in rest) and not is_temp(rest[-1], cwd):
                    return tool + " -i"

        # python -c / node -e / a throwaway script from /tmp
        for i, name in enumerate(names):
            if not INTERPRETER.match(name):
                continue
            rest = tokens[i + 1:]
            for flag, code in zip(rest, rest[1:]):
                if CODE_FLAG.match(flag) and code_writes(code, cwd):
                    return "a script that writes files"
            script = next((t for t in rest if not t.startswith("-")), None)
            if script and is_temp(script, cwd):
                try:
                    with open(os.path.join(cwd, script), encoding="utf-8") as file:
                        if code_writes(file.read(), cwd):
                            return "a temporary script that writes files"
                except (OSError, UnicodeDecodeError):
                    pass
            break

        # echo/printf/heredoc > file, ... | tee file
        is_text = head in ("echo", "printf") or (head in ("cat", "tee") and "<<" in tokens)
        if is_text:
            for operator, target in zip(tokens, tokens[1:]):
                if operator in (">", ">>", ">|") and not is_temp(target, cwd):
                    return "writing text into a file with a redirect"
        if head == "tee" and (is_text or text_source):
            stop = next((i for i, t in enumerate(tokens) if set(t) <= set("<>")), len(tokens))
            targets = [t for t in tokens[1:stop] if not t.startswith("-")]
            if any(not is_temp(t, cwd) for t in targets):
                return "writing text into a file with tee"
        text_source = is_text
    return None


def main():
    try:
        data = json.load(sys.stdin)
        found = check(data["tool_input"]["command"], data.get("cwd") or os.getcwd())
    except Exception:
        return
    if found:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    f"Blocked by the user's hook: {found}. Change files with the Edit tool "
                    "(several edits = several Edit calls) and create them with Write. "
                    "Do not work around this with another shell command. If it really has to be "
                    "a script (e.g. a mass replacement across many files), ask the user first."
                ),
            }
        }))


main()
