"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from fractions import Fraction

from quran import Audit, find

audit = Audit(__file__)
security = audit.words("Amn lemma", find(">amon"), 5)
faith = audit.words("Īmān lemma", find("<iyma`n"), 45)
disbelief = audit.words("Kufr lemma", find("kufor"), 37)
ingratitude = audit.words("Kufūr lemma", find("kufuwr"), 3)
audit.measure("Security divided by ingratitude", str(Fraction(security, ingratitude)), "5/3")
audit.measure("Faith divided by the two selected K-F-R nouns",
              str(Fraction(faith, disbelief + ingratitude)), "9/8")
audit.measure("Faith plus security divided by the two selected K-F-R nouns",
              str(Fraction(faith + security, disbelief + ingratitude)), "5/4")
audit.words("All tokens tagged with root ʾ-M-N", find(root="Amn"))
audit.words("All tokens tagged with root K-F-R", find(root="kfr"))
audit.save()
