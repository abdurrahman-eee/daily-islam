"""Check how chapter patterns and verse-gap comparisons depend on their rules."""

import csv
import random
import sys
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from functools import cache
from itertools import product
from math import comb, sqrt
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, find, has_heading, ordinals, scripture


PHI = (1 + sqrt(5)) / 2
TRIALS = 30000
SEED = 6201
BLOCK_WIDTH = 12
SOURCE = "Uthmani"

METALS = {
    "Silver": ("fiD~ap", {"melting": Decimal("961.78")}),
    "Iron": ("Hadiyd", {"melting": Decimal("1538"), "boiling": Decimal("2862")}),
    "Gold": ("*ahab", {"melting": Decimal("1064.18")}),
}
HEAT_LEMMAS = ("naAr", "Har~", "Haruwr", "yuHomaY`")
BOUNDARIES = {
    "exclude both": -1,
    "ordinal difference": 0,
    "include both": 1,
}


@dataclass(frozen=True)
class ChapterStats:
    even_count: int
    even_sum: int
    odd_sum: int
    repeated_sum: int
    unique_sum: int

    @property
    def phi_distance(self):
        return abs(self.repeated_sum / self.unique_sum - PHI) if self.unique_sum else float("inf")


def chapter_stats(sizes):
    values = [c + count for c, count in enumerate(sizes, start=1)]
    frequencies = Counter(values)
    even = [value for value in values if value % 2 == 0]
    even_sum = sum(even)
    repeated = sum(value for value in values if frequencies[value] > 1)
    return ChapterStats(len(even), even_sum, sum(values) - even_sum, repeated, sum(values) - repeated)


def make_blocks(sizes, width):
    return [sizes[start:start + width] for start in range(0, len(sizes), width)]


def parity_distribution(blocks):
    """Exact weights for the count of even chapter-plus-verse sums."""
    total = Counter({0: 1})
    first_chapter = 1
    for block in blocks:
        odd_positions = sum(c % 2 for c in range(first_chapter, first_chapter + len(block)))
        even_positions = len(block) - odd_positions
        odd_sizes = sum(n % 2 for n in block)
        distribution = Counter()
        # x counts the odd verse counts assigned to even chapter numbers.
        for x in range(max(0, odd_sizes - odd_positions), min(odd_sizes, even_positions) + 1):
            same_parity = even_positions + odd_sizes - 2 * x
            distribution[same_parity] = comb(even_positions, x) * comb(odd_positions, odd_sizes - x)
        combined = Counter()
        for (before, a), (current, b) in product(total.items(), distribution.items()):
            combined[before + current] += a * b
        total = combined
        first_chapter += len(block)
    return total


def shuffle_study(audit, sizes, observed):
    audit.measure("Seeded arrangements per chapter shuffle model", TRIALS)
    audit.measure("Seed reset before each shuffle model", SEED)
    for name, width in (("Unrestricted chapter shuffle", len(sizes)),
                        ("Shuffle within consecutive 12-chapter blocks", BLOCK_WIDTH)):
        blocks = make_blocks(sizes, width)
        distribution = parity_distribution(blocks)
        parity_probability = distribution[observed.even_count] / distribution.total()

        rng = random.Random(SEED)
        hits = Counter()
        for _ in range(TRIALS):
            permuted = []
            for block in blocks:
                shuffled = list(block)
                rng.shuffle(shuffled)
                permuted.extend(shuffled)
            current = chapter_stats(permuted)
            parity = current.even_count == observed.even_count
            subtotal = current.even_sum == observed.even_sum
            near_phi = current.phi_distance <= observed.phi_distance
            hits.update(
                key for key, hit in (
                    ("57 even and 57 odd", parity),
                    ("even subtotal equals the verse total", subtotal),
                    ("both parity conditions", parity and subtotal),
                    ("repeated/unique ratio as close to phi", near_phi),
                    ("all three conditions", parity and subtotal and near_phi),
                ) if hit
            )
        audit.measure(f"{name}: exact probability of 57 even sums", f"{parity_probability:.6%}")
        for key in ("57 even and 57 odd", "even subtotal equals the verse total",
                    "both parity conditions", "repeated/unique ratio as close to phi",
                    "all three conditions"):
            frequency = hits[key]
            audit.measure(f"{name}: {key}", f"{frequency:,} / {TRIALS:,} ({frequency / TRIALS:.6%})")
        subtotal_hits = hits["even subtotal equals the verse total"]
        conditional = (f"{hits['both parity conditions']} / {subtotal_hits}"
                       if subtotal_hits else "undefined")
        audit.measure(f"{name}: 57 even sums among trials with the even subtotal match", conditional)
        if not hits["repeated/unique ratio as close to phi"]:
            audit.measure(f"{name}: one-sided 95% upper bound for a zero-hit rate at this trial count",
                          f"{1 - 0.05 ** (1 / TRIALS):.6%}")


def chapter_audit(audit):
    counts = {}
    for edition in EDITIONS:
        counts[edition] = tuple(len(verses) for verses in scripture(edition).values())
    audit.measure("Both Arabic editions have the same per-chapter numbering",
                  len(set(counts.values())) == 1, True)
    sizes = counts[SOURCE]
    observed = chapter_stats(sizes)
    audit.measure("Chapter number plus verse count: number of even sums", observed.even_count, 57)
    audit.measure("Chapter number plus verse count: even subtotal", observed.even_sum, 6236)
    audit.measure("Chapter number plus verse count: odd subtotal", observed.odd_sum, 6555)
    audit.measure("Published repeated/unique chapter ratio",
                  f"{observed.repeated_sum}/{observed.unique_sum}", "7906/4885")
    audit.measure("Published repeated/unique chapter ratio, distance from phi",
                  f"{observed.phi_distance:.9f}")
    values = Counter(c + n for c, n in enumerate(sizes, start=1))
    repeated_values = sum(n for n, count in values.items() if count > 1)
    audit.measure("Repeated/unique ratio counting each distinct repeated value once",
                  f"{repeated_values / observed.unique_sum:.9f}")

    with_headings = tuple(n + has_heading(SOURCE, c) for c, n in enumerate(sizes, start=1))
    shortened_nine = tuple(n - 2 if c == 9 else n for c, n in enumerate(sizes, start=1))
    for label, alternative in (("Count each unnumbered Basmala as an extra unit", with_headings),
                               ("Hypothetically omit the last two units of chapter 9", shortened_nine)):
        alternative_stats = chapter_stats(alternative)
        audit.measure(f"{label}: number of even sums", alternative_stats.even_count)
        audit.measure(f"{label}: even subtotal minus number of units",
                      alternative_stats.even_sum - sum(alternative))
        audit.measure(f"{label}: repeated/unique chapter ratio",
                      f"{alternative_stats.repeated_sum / alternative_stats.unique_sum:.9f}")
    shuffle_study(audit, sizes, observed)


@cache
def ordinal_maps():
    numbered = ordinals(SOURCE)
    extra = {}
    offset = 0
    for chapter in scripture(SOURCE):
        offset += has_heading(SOURCE, chapter)
        extra[chapter] = offset
    with_headings = {ref: n + extra[ref[0]] for ref, n in numbered.items()}
    return numbered, with_headings


def verse_reference(ref):
    return f"{ref[0]}:{ref[1]}"


def check_published_gaps(audit):
    numbered, with_headings = ordinal_maps()
    for material, first, last, expected, convention in (
        ("Sun effective temperature comparison", (2, 258), (91, 1), 5778, "exclude both"),
        ("Silver melting, first path", (3, 14), (9, 34), 961, "exclude both"),
        ("Silver melting, alternate endpoint", (3, 14), (9, 35), 962, "exclude both"),
        ("Iron melting", (17, 50), (34, 10), 1538, "include both"),
        ("Iron boiling", (18, 96), (57, 25), 2862, "exclude both"),
        ("Gold melting, first path", (3, 14), (10, 8), 1064, "exclude both"),
        ("Gold melting, second path", (22, 23), (35, 21), 1064, "include both"),
    ):
        refs = f"{verse_reference(first)} to {verse_reference(last)}"
        for name, adjustment in BOUNDARIES.items():
            audit.measure(f"{material}, {refs}, numbered verses, {name}",
                          numbered[last] - numbered[first] + adjustment,
                          expected if name == convention else None)
        audit.measure(f"{material}, {refs}, adding internal unnumbered headings, {convention}",
                      with_headings[last] - with_headings[first] + BOUNDARIES[convention])


def rounded_targets(celsius):
    """Keep Celsius floor and nearest targets distinct when they differ."""
    def nearest(value):
        return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))

    return {
        "Celsius floor or nearest": {int(celsius), nearest(celsius)},
        "Kelvin nearest": {nearest(celsius + Decimal("273.15"))},
        "Fahrenheit nearest": {nearest(celsius * Decimal("1.8") + 32)},
    }


def scan_candidates(audit):
    numbered, _ = ordinal_maps()
    thermal = find(*HEAT_LEMMAS)
    thermal_refs = {row.ref[:2] for row in thermal}
    audit.words("Selected thermal-lemma tokens, including figurative uses", thermal)
    audit.measure("Distinct verses with the selected thermal lemmas", len(thermal_refs))
    records = []
    for metal, (lemma, processes) in METALS.items():
        mentions = find(lemma)
        audit.words(f"{metal} Corpus lemma {lemma}, all senses", mentions)
        if metal == "Iron":
            # In 50:22 حَدِيدٌ describes sharp vision. The Corpus assigns the same lemma.
            mentions = tuple(row for row in mentions if row.ref[:2] != (50, 22))
            audit.words("Iron search anchors after excluding the sharp-vision sense", mentions)
        material = {row.ref[:2] for row in mentions}
        for process, celsius in processes.items():
            target = int(celsius.quantize(Decimal(1), rounding=ROUND_HALF_UP))
            # For ordinal difference d there are N-d ordered pairs at that distance.
            distances = {target - adjustment for adjustment in BOUNDARIES.values()}
            anywhere = sum(len(numbered) - distance for distance in distances if 0 < distance < len(numbered))
            audit.measure(f"{metal} {process}, nearest Celsius: pairs at that count if all verses are admissible",
                          anywhere)
        for pool_name, end_verses in (("same material", material),
                                      ("same material or selected thermal lemma", material | thermal_refs)):
            pairs = tuple((left, right) for left, right in product(sorted(material), sorted(end_verses))
                          if numbered[left] < numbered[right])
            audit.measure(f"{metal}, ending in {pool_name}: candidate verse pairs", len(pairs))
            for process, celsius in processes.items():
                for units, targets in rounded_targets(celsius).items():
                    exact = set()
                    within_one = set()
                    for left, right in pairs:
                        distance = numbered[right] - numbered[left]
                        for name, adjustment in BOUNDARIES.items():
                            count = distance + adjustment
                            error = min(abs(count - target) for target in targets)
                            if error <= 1:
                                within_one.add((left, right))
                                if error == 0:
                                    exact.add((left, right))
                                records.append((metal, process, pool_name, units,
                                                ", ".join(map(str, sorted(targets))),
                                                verse_reference(left), verse_reference(right),
                                                name, count, error))
                    prefix = f"{metal} {process}, {units}, ending in {pool_name}"
                    audit.measure(f"{prefix}: distinct pairs with an exact hit in any boundary convention",
                                  len(exact))
                    audit.measure(f"{prefix}: distinct pairs within one in any boundary convention",
                                  len(within_one))
    with (audit.folder / "verse-gap-candidates.tsv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(("material", "process", "endpoint_selection", "unit_and_rounding", "target",
                         "first_verse", "last_verse", "boundary_rule", "verse_count", "error"))
        writer.writerows(records)


def main():
    audit = Audit(__file__)
    chapter_audit(audit)
    check_published_gaps(audit)
    scan_candidates(audit)
    audit.save()


if __name__ == "__main__":
    main()
