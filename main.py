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


sample = "hai 1"

match = re.search(VAR, sample)

if match:
    print(match.group())
