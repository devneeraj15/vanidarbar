"""Checks on Devanagari verse: do the lines rhyme, and does a doha keep its 13 + 11 beats?"""
import re
import unicodedata

VOWELS = dict(zip("अआइईउऊऋएऐओऔऑ", ["a", "A", "i", "I", "u", "U", "ri", "e", "E", "o", "O", "O"]))
SIGNS = dict(zip("ािीुूृेैोौॉ", ["A", "i", "I", "u", "U", "ri", "e", "E", "o", "O", "O"]))
SHORT = {"a", "i", "u", "ri"}
VIRAMA, NUKTA, ANUSVARA, VISARGA, CANDRABINDU = "्", "़", "ं", "ः", "ँ"


def syllables(word):
    """Split a word into [consonants, vowel, has anusvara or visarga]."""
    out, onset = [], ""
    for ch in unicodedata.normalize("NFD", word):
        if ch in VOWELS:
            out.append([onset, VOWELS[ch], False])
            onset = ""
        elif ch in SIGNS and out:
            out[-1][1] = SIGNS[ch]
        elif ch == VIRAMA and out:
            onset = out.pop()[0] + ch
        elif ch in (ANUSVARA, VISARGA) and out:
            out[-1][2] = True
        elif "क" <= ch <= "ह":
            out.append([onset + ch, "a", False])
            onset = ""
    return out


def words(line):
    return re.findall(r"[\u0900-\u0963\u0970-\u097f]+", line)


def beats(line):
    """Count matras: a short syllable is 1, a long vowel, anusvara or following conjunct makes 2."""
    total = 0
    for word in words(line):
        parts = syllables(word)
        for i, (_, vowel, nasal) in enumerate(parts):
            closed = i + 1 < len(parts) and VIRAMA in parts[i + 1][0] and not parts[i + 1][0].endswith("्ह")
            total += 2 if vowel not in SHORT or nasal or closed else 1
    return total


def _rhyme_sound(word):
    parts = syllables(word)
    if not parts:
        return ""
    onset, vowel, _ = parts[-1]
    onset = onset.split(VIRAMA)[-1]
    if vowel == "a" and len(parts) > 1:  # the final short a is silent, so go back one vowel
        return parts[-2][1] + onset
    return onset + vowel


def rhymes(first, second):
    """True if two lines rhyme, allowing a repeated refrain (radif) after the rhyme."""
    a, b = words(first), words(second)
    while a and b and a[-1] == b[-1]:
        a.pop(), b.pop()
    return bool(a and b) and _rhyme_sound(a[-1]) == _rhyme_sound(b[-1])


def lines(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def doha_problem(text):
    rows = lines(text)
    if len(rows) != 2:
        return f"it must be exactly 2 lines, not {len(rows)}"
    if not rhymes(*rows):
        return f"the lines end in '{words(rows[0])[-1]}' and '{words(rows[1])[-1]}', which do not rhyme"
    if doha_drift(text) > 8:
        return "the halves are far from 13 and 11 matras"
    return None


def doha_drift(text):
    """How many beats a doha is away from the 13 + 11, 13 + 11 pattern. 0 is perfect."""
    drift = 0
    for row in lines(text):
        halves = re.split(r"[,،;]", row, maxsplit=1)
        if len(halves) == 2:
            drift += abs(beats(halves[0]) - 13) + abs(beats(halves[1]) - 11)
        else:
            drift += abs(beats(row) - 24) + 2
    return drift


def sher_problem(urdu):
    """Check an Urdu-script sher: two lines whose rhyming words differ, before any shared refrain."""
    rows = [re.findall(r"[\u0620-\u06d3]+", re.sub(r"[\u064b-\u065f]", "", line)) for line in lines(urdu)]
    if len(rows) != 2:
        return f"it must be exactly 2 lines, not {len(rows)}"
    a, b = rows
    while a and b and a[-1] == b[-1]:
        a.pop(), b.pop()
    if not a or not b or a[-1][-2:] != b[-1][-2:]:
        return "the two lines do not rhyme before the refrain"
    if sher_drift(urdu) > 12:
        return "the two lines are not of similar length"
    return None


def sher_drift(urdu):
    """How unequal the two lines are, in letters. A real sher has one metre for both."""
    sizes = [len(re.findall(r"[\u0620-\u06d3]", line)) for line in lines(urdu)]
    return abs(sizes[0] - sizes[1])


def _abhanga_charans(text):
    return [[c.strip() for c in re.split(r"[।|॥]+", row) if words(c)] for row in lines(text)]


def abhanga_problem(text):
    rows = _abhanga_charans(text)
    if not 2 <= len(rows) <= 4 or any(len(row) != 2 for row in rows):
        return "it must be 2 to 4 lines, each with two halves written as: half । half ॥"
    for first, second in rows:
        if not rhymes(first, second):
            return f"'{words(first)[-1]}' and '{words(second)[-1]}' do not rhyme"
    if "कोड्या" not in text.split("\n")[-1]:
        return "the last line must carry the signature 'म्हणे कोड्या'"
    if abhanga_drift(text) > 8:
        return "the halves are far from 8 syllables each"
    return None


def abhanga_drift(text):
    """How many syllables the halves are away from 8 each. 0 is perfect."""
    return sum(abs(sum(len(syllables(w)) for w in words(c)) - 8) for row in _abhanga_charans(text) for c in row)


def hindi_problem(text):
    """The royal style sometimes slides from Sanskritised Hindi into actual Sanskrit."""
    return None if re.search(r"(?:^|\s)(है|हैं|का|की|को|ने)(?=[\s।!?,])", text) else "it is Sanskrit, not Hindi"
