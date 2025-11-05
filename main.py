"""
Code Contractors - S-2L
Centeno, Peter Jehmuel
Jamison, Leon Emmanuel O. 2023-15530
Prudencio, Yhannis Geosh

Final project for CMSC 124
This is a program that simulates a lexical analyzer bla bla bla...
"""

import re  # Regular expressions library

# Identifiers
VAR = "[A-Za-z][A-Za-z0-9]*"
FUN = "[A-Za-z][A-Za-z0-9]*"
LOOP = "[A-Za-z][A-Za-z0-9]*"

# Literals
NUMBR = "[0-9]+"
NUMBAR = r"[0-9]+\.[0-9]+"
YARN = '^"[^"]*"$'
TROOF = "^(WIN | FAIL)$"
TYPE = "^(NUMBR|NUMBAR|YARN|TROOF|NOOB)$"

# Keywords
HAI = "^HAI$"
KTHXBYE = "^KTHXBYE$"
WAZZUP = "^WAZZUP$"
BUHBYE = "^BUHBYE$"
BTW = "^BTW$"
OBTW = "^OBTW$"
TLDR = "^TLDR$"
I_HAS_A = "^I HAS A$"
ITZ = "^ITZ$"
R = "^R$"
SUM_OF = "^SUM OF$"
DIFF_OF = "^DIFF OF$"
PRODUKT_OF = "^PRODUKT OF$"
QUOSHUNT_OF = "^QUOSHUNT OF$"
MOD_OF = "^MOD_OF$"
BIGGR_OF = "^BIGGR_OF$"
SMALLR_OF = "^SMALLR_OF$"
BOTH_OF = "^BOTH_OF$"
EITHER_OF = "^EITHER_OF$"
WON_OF = "^WON_OF$"


sample = "hai 1"
number = "1234"

match = re.search(VAR, sample)

if match:
    print(match.group())

match = re.search(NUMBR, number)

if match:
    print(match.group())