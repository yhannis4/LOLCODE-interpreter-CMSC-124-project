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
NOT = "^NOT$"
ANY_OF = "^ANY_OF$"
ALL_OF = "^ALL_OF$"
BOTH_SAEM = "^BOTH SAEM$"
DIFFRINT = "^DIFFRINT$"
SMOOSH = "^SMOOSH$"
MAEK = "^MAEK$"
A = "^A$"
IS_NOW_A = "^IS NOW A$"
VISIBLE = "^VISIBLE$"
GIMMEH = "^GIMMEH$"
O_RLY = "^O RLY?$"
YA_RLY = "^YA RLY$"
MEBBE = "^MEBBE$"
NO_WAI = "^NO WAI$"
OIC = "^OIC$"
WTF = "^WTF?$"
OMG = "^OMG$"
OMGWTF = "^OMGWTF$"
IM_IN_YR = "^IM IN YR$"
UPPIN = "^UPPIN$"
NERFIN = "^NERFIN$"
YR = "^YR$"
TIL = "^TIL$"
WILE = "^WILE$"
IM_OUTTA_YR = "^IM OUTTA YR$"
HOW_IZ_I = "^HOW IZ I$"
IF_U_SAY_SO = "^IF U SAY SO$"
GTFO = "^GTFO$"
FOUND_YR = "^FOUND YR$"
I_IZ = "^I IZ$"
MKAY = "^MKAY$"


sample = "hai 1"
number = "1234"

match = re.search(VAR, sample)

if match:
    print(match.group())

match = re.search(NUMBR, number)

if match:
    print(match.group())


def openedCorrectly():
    while True:
        prompt = input("")
        if prompt.startswith("HAI"):
            parts = prompt.split()

            # parts contains HAI and the number, check if the number is <number><.><number>
            if len(parts) == 2 and parts[1].replace('.', '', 1).isdigit():
                print(f"[SYSTEM]: LOLCODE version {parts[1]} detected. Starting program...\n")
                return True
            else:
                print("[ERROR]: Invalid or missing version number after HAI. Example: HAI 1.2")

        else:
            print("[ERROR] Unknown command. Program must start with 'HAI <verNum>'")


def main():
    # wait for HAI to open program, starts only when it's used (as longas may HAI and number, ok magstart)
    started = openedCorrectly()

    while True:
        cmd = input("[SYSTEM]: ")
        print(cmd)

        if cmd == ("K THX BYE"):
            break


if __name__ == "__main__":
    main()