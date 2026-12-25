"""Written-form numbers for Riku transcripts: deterministic, offline, standard library only.

A run of number words is rewritten only when the whole run is one well-formed
number or year. Anything ambiguous ("six thirty", "twenty four seven", "five five
five one two") stays in words, because a wrong number is worse than a spelled one.
Ported line for line to the PrivateFlow apps.
"""
from __future__ import annotations

_UNITS = {w: n for n, w in enumerate("one two three four five six seven eight nine".split(), 1)}
_TEENS = {w: n for n, w in enumerate("ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), 10)}
_TENS = {w: n * 10 for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
_SCALES = {"hundred": 100, "thousand": 1000}
_NUMBERS = frozenset(_UNITS) | frozenset(_TEENS) | frozenset(_TENS) | frozenset(_SCALES) | {"zero"}
_MAGNITUDES = {"million": 10**6, "billion": 10**9, "trillion": 10**12}
_CENTURIES = {"eighteen": 1800, "nineteen": 1900, "twenty": 2000}
_ORDINALS = frozenset("first second third fourth fifth sixth seventh eighth ninth".split())
_MILESTONES = {"tenth": "10th", "twentieth": "20th", "thirtieth": "30th", "fortieth": "40th", "fiftieth": "50th",
               "sixtieth": "60th", "seventieth": "70th", "eightieth": "80th", "ninetieth": "90th"}
_LATER_ORDINALS = frozenset(_MILESTONES) | frozenset("eleventh twelfth thirteenth fourteenth fifteenth sixteenth "
                                                     "seventeenth eighteenth nineteenth hundredth thousandth".split())
_FRACTIONS = frozenset("hundredth hundredths thousandth thousandths millionth billionth".split())
_MILESTONE_NOUNS = frozenset("anniversary anniversaries century centuries amendment edition birthday floor congress "
                             "session parliament decade percentile minute hour day".split())
_MEASURES = frozenset("year years month months week weeks day days hour hours minute minutes second seconds degree "
                      "degrees meter meters kilogram kilograms kilometer kilometers mile miles foot feet inch inches "
                      "pound pounds gram grams".split())
_CURRENCY = {"dollar": "$", "dollars": "$", "euro": "€", "euros": "€"}
_YEAR_CUES = frozenset("in since by until till from during before after around circa year of january february march "
                       "april may june july august september october november december".split())
_VAGUE = frozenset("few couple several many".split())
_JOINS = frozenset(("or", "to", "and"))


def _tokenize(text: str) -> tuple[list[str], list[str], str]:
    """Tokens, the whitespace before each, and the trailing whitespace."""
    tokens, gaps, gap, i = [], [], "", 0
    while i < len(text):
        c, j = text[i], i + 1
        if c.isspace():
            gap += c
        else:
            if c.isalpha() or c in "'’":
                while j < len(text) and (text[j].isalpha() or text[j] in "'’"):
                    j += 1
            elif "0" <= c <= "9":
                while j < len(text) and "0" <= text[j] <= "9":
                    j += 1
            tokens.append(text[i:j])
            gaps.append(gap)
            gap = ""
        i = j
    return tokens, gaps, gap


def _below_hundred(words: list[str]) -> int | None:
    if len(words) == 1:
        return _UNITS.get(words[0]) or _TEENS.get(words[0]) or _TENS.get(words[0])
    if len(words) == 2 and words[0] in _TENS and words[1] in _UNITS:
        return _TENS[words[0]] + _UNITS[words[1]]
    return None


def _scaled(words: list[str], scale: str, below) -> int | None:
    """`[count] scale [and] [rest]`, or a plain smaller number when the scale is absent."""
    if scale not in words:
        return below(words)
    at = words.index(scale)
    count = below(words[:at]) if at else 1
    rest = words[at + 1:]
    if rest[:1] == ["and"]:
        rest = rest[1:]
    tail = below(rest) if rest else 0
    return None if count is None or tail is None else count * _SCALES[scale] + tail


def _cardinal(words: list[str]) -> int | None:
    if words == ["zero"]:
        return 0
    return _scaled(words, "thousand", lambda w: _scaled(w, "hundred", _below_hundred))


def _year(words: list[str], cue: str) -> int | None:
    """"nineteen ninety eight", "twenty oh five"; "twenty thirty" only after a word such as "in"."""
    if len(words) < 2 or words[0] not in _CENTURIES:
        return None
    if words[1] == "oh":
        return _CENTURIES[words[0]] + _UNITS[words[2]] if len(words) == 3 and words[2] in _UNITS else None
    rest = _below_hundred(words[1:])
    if rest is None or rest < 10 or (words[0] == "twenty" and len(words) == 2 and words[1] in _TENS and cue not in _YEAR_CUES):
        return None
    return _CENTURIES[words[0]] + rest


def _digits(value: int) -> str:
    return f"{value:,}" if value >= 10_000 else str(value)


def normalize_text(text: str) -> str:
    """Rewrite unambiguous spoken numbers in `text`; everything else is returned unchanged."""
    tokens, gaps, trailing = _tokenize(text)
    low = [t.lower() for t in tokens]
    n = len(tokens)
    out: list[str] = []

    def word(k: int) -> str:
        return low[k] if 0 <= k < n else ""

    def glued(k: int) -> bool:
        """A hyphen with no space on either side."""
        return 0 < k < n - 1 and tokens[k] == "-" and not gaps[k] and not gaps[k + 1]

    def run(start: int) -> tuple[list[str], int]:
        """The longest stretch of number words from `start`, and the index after it."""
        words, k = [], start
        while k < n:
            w = low[k]
            if w in _NUMBERS:
                words.append(w)
            elif w == "and" and words and words[-1] in _SCALES and word(k + 1) in _NUMBERS:
                words.append(w)
            elif w == "oh" and len(words) == 1 and words[0] in _CENTURIES and word(k + 1) in _UNITS:
                words.append(w)
            elif glued(k) and words and ((words[-1] in _TENS and low[k + 1] in _UNITS) or low[k + 1] in _SCALES):
                pass
            else:
                break
            k += 1
        return words, k

    def keep(start: int, end: int) -> int:
        out.extend(gaps[k] + tokens[k] for k in range(start, end))
        return end

    def shared(value: int, decimals: str, start: int) -> int:
        """Where "two or three hundred" or "ten to twenty dollars" ends: two numbers that share one scale or
        unit stay in words, because "two or 300" says something else. 0 when the second stands alone."""
        words, end = run(start + 1 if word(start) == "a" and word(start + 1) in _SCALES else start)
        second = _cardinal(words)
        if second is None:
            return 0
        scales = [k for k, w in enumerate(words) if w in _SCALES]
        count = (_cardinal(words[:scales[-1]]) or 1) if scales else 0
        unit = word(end)
        money = unit in _CURRENCY or (unit in _MAGNITUDES and word(end + 1) in _CURRENCY)
        small = value < 10 and not decimals and (unit in _MAGNITUDES or unit in _MEASURES or unit in ("percent", "per"))
        return end if count > value or money or small else 0

    i = 0
    while i < n:
        w = low[i]
        if w in _MILESTONES and word(i + 1) in _MILESTONE_NOUNS:
            out.append(gaps[i] + _MILESTONES[w])
            i += 1
            continue
        article = w == "a" and word(i + 1) in _SCALES
        if w not in _NUMBERS and not article:
            i = keep(i, i + 1)
            continue
        first = i + 1 if article else i
        words, end = run(first)
        before = word(i - 1)
        value = _cardinal(words)
        while value is None and "and" in words and _year(words, before) is None:
            # "one hundred and two hundred" is two numbers.
            words = words[:len(words) - 1 - words[::-1].index("and")]
            end = max(k for k in range(first, end) if low[k] == "and")
            value = _cardinal(words)
        year = _year(words, before) if value is None else None

        unit = word(end)
        if (value is None and year is None
                or before in _MAGNITUDES or before[:1].isdigit()
                or (words[0] in _SCALES and (before in _VAGUE or before == "half" or (before == "of" and not article)))
                or (glued(i - 1) and word(i - 2) in _UNITS)
                or (glued(end) and word(end + 1) in _UNITS)
                or unit in _FRACTIONS
                or ((words[-1] in _TENS or words[-1] in _SCALES)
                    and (unit in _ORDINALS or (glued(end) and word(end + 1) in _ORDINALS)))):
            i = keep(i, end)
            continue
        if words[-1] in _SCALES:
            k = end + 1 if unit == "and" or glued(end) else end
            if word(k) in _ORDINALS or word(k) in _LATER_ORDINALS:
                i = keep(i, k + 1)  # "the two hundred and fiftieth"
                continue
        if year is not None:
            follows = word(end + 1) if glued(end) else unit
            if follows in _MEASURES or follows in _CURRENCY or follows in ("percent", "per"):
                i = keep(i, end)
            else:
                out.append(gaps[i] + str(year))
                i = end
            continue

        decimals = ""
        if unit == "point":
            k = end + 1
            while word(k) in _UNITS or word(k) in ("zero", "oh"):
                decimals += str(_UNITS.get(low[k], 0))
                k += 1
            if decimals:
                decimals, end, unit = "." + decimals, k, word(k)
        both = shared(value, decimals, end + 1) if unit in _JOINS else 0
        if both:
            i = keep(i, both)
            continue
        percent = unit == "percent" or (unit == "per" and word(end + 1) == "cent")
        scaled = unit in _MAGNITUDES or (unit == "thousand" and decimals != "")
        exact = percent or scaled or unit in _CURRENCY
        if decimals and before == "at" and value == 1 and not exact and unit not in _MEASURES:
            i = keep(i, end)  # "at one point two people left"
            continue
        if len(words) == 1 and words[0] in _SCALES and not exact:
            i = keep(i, end)  # "a hundred people"
            continue

        number = _digits(value) + decimals
        if scaled:
            total, k = value * _MAGNITUDES.get(unit, 1000), end + 1
            tail, after = run(k + 1 if word(k) == "and" else k)
            if tail and word(k) != "and":
                rest = _cardinal(tail)
                if decimals or rest is None or word(after) in _MAGNITUDES:
                    i = keep(i, after)
                    continue
                number, end = _digits(total + rest), after
            else:
                number, end = f"{number}{gaps[end]}{tokens[end]}", k
            if word(end) in _CURRENCY:
                number, end = _CURRENCY[low[end]] + number, end + 1
        elif percent:
            number, end = number + "%", end + (1 if unit == "percent" else 2)
        elif unit in _CURRENCY:
            number, end = _CURRENCY[unit] + number, end + 1
        elif value < 10 and not decimals and not (unit in _MEASURES and value >= 2):
            i = keep(i, end)
            continue
        out.append(gaps[i] + number)
        i = end
    return "".join(out) + trailing
