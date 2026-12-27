"""A lawyer's redline of a clause: what was deleted, what was added, and nothing else."""

import difflib
import re


def _word_operations(original, revised):
    """Word-level edits, with changes separated by only a word or two run together.

    Without the second step a rewritten sentence reads as confetti: single kept words
    ("the", "of") stranded between deletions and insertions.
    """
    before = re.findall(r"\s+|\S+", original)
    after = re.findall(r"\s+|\S+", revised)
    codes = difflib.SequenceMatcher(None, before, after, autojunk=False).get_opcodes()
    merged = []
    for number, (tag, a_start, a_end, b_start, b_end) in enumerate(codes):
        kept_words = sum(1 for token in before[a_start:a_end] if not token.isspace())
        stranded = tag == "equal" and 0 < number < len(codes) - 1 and kept_words <= 2
        changed = tag != "equal" or stranded
        if merged and changed and merged[-1][0]:
            merged[-1][2], merged[-1][4] = a_end, b_end
        else:
            merged.append([changed, a_start, a_end, b_start, b_end])
    operations = []
    for changed, a_start, a_end, b_start, b_end in merged:
        removed, added = "".join(before[a_start:a_end]), "".join(after[b_start:b_end])
        if not changed:
            operations.append({"op": "equal", "text": removed})
            continue
        if removed:
            operations.append({"op": "delete", "text": removed})
        if added:
            operations.append({"op": "insert", "text": added})
    return operations


def word_diff(original, revised):
    """A redline as `[{"op": equal|delete|insert, "text": ...}]`.

    Paragraphs are paired first, so a new or removed sub-clause is shown whole and the
    word-by-word comparison only runs between paragraphs that are versions of each other.
    """
    before = [part for part in re.findall(r".+?(?:\n\s*\n|\Z)|\s+", original, re.DOTALL) if part]
    after = [part for part in re.findall(r".+?(?:\n\s*\n|\Z)|\s+", revised, re.DOTALL) if part]
    alike = [[difflib.SequenceMatcher(None, old.split(), new.split(), autojunk=False).ratio() for new in after]
             for old in before]
    best = [[0.0] * (len(after) + 1) for _ in range(len(before) + 1)]
    for a in range(len(before) - 1, -1, -1):
        for b in range(len(after) - 1, -1, -1):
            pair = alike[a][b] + best[a + 1][b + 1] if alike[a][b] >= 0.35 else -1.0
            best[a][b] = max(pair, best[a + 1][b], best[a][b + 1])
    operations = []

    def add(op, text):
        if operations and operations[-1]["op"] == op:
            operations[-1]["text"] += text
        else:
            operations.append({"op": op, "text": text})

    a = b = 0
    while a < len(before) or b < len(after):
        if a < len(before) and b < len(after) and alike[a][b] >= 0.35 and best[a][b] == alike[a][b] + best[a + 1][b + 1]:
            for operation in _word_operations(before[a], after[b]):
                add(operation["op"], operation["text"])
            a, b = a + 1, b + 1
        elif a < len(before) and (b == len(after) or best[a][b] == best[a + 1][b]):
            add("delete", before[a])
            a += 1
        else:
            add("insert", after[b])
            b += 1
    return operations
