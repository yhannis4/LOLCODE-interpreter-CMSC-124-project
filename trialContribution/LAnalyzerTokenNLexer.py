NUMBR = '0123456789'
TROOF = ("WIN", "FAIL")
TYPES = ("NUMBR", "NUMBAR", "YARN", "TROOF", "NOOB")

KEYWORDS = (
    "HAI", "KTHXBYE", "WAZZUP", "BUHBYE", "BTW", "OBTW", "TLDR",
    "ITZ", "AN", "R", "MAEK", "VISIBLE", "GIMMEH", "MEBBE", "OIC",
    "WTF?", "OMG", "OMGWTF", "UPPIN", "NERFIN", "YR", "TIL",
    "WILE", "GTFO", "MKAY"
)

MULTI_KEYWORDS = (
    "I HAS A", "IS NOW A", "O RLY?", "YA RLY?", "NO WAI",
    "IM IN YR", "IM OUTTA YR", "HOW IZ I", "IF U SAY SO",
    "FOUND YR", "I IZ"
)


OPERATORS = (
    "NOT", "DIFFRINT", "SMOOSH"
)

# implemented all of these, double check later
MULTI_OPERATORS = (
    "SUM OF", "DIFF OF", "PRODUKT OF", "QUOSHUNT OF", "MOD OF",
    "BIGGR OF", "SMALLR OF", "BOTH OF", "EITHER OF", "WON OF",
    "ANY OF", "ALL OF", "BOTH SAEM"
)

LC_KEYWORD = "KEYWORD"
LC_TYPE = "TYPE"
LC_IDENTIFIER = "IDENTIFIER"
LC_NUMBR_LIT = "NUMBR"
LC_NUMBAR_LIT = "NUMBAR"
LC_YARN_LIT = "YARN"
LC_TROOF_LIT = "TROOF"
LC_OPERATOR = "OPERATOR"
LC_UNKNOWN = "UNKNOWN"

# added line and column in the token classfor showing where the mistake is
class Token:
    def __init__(self, tokenType, value, line=None, column=None):
        self.tokenType = tokenType
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        loc = f"(line {self.line}, col {self.column})"
        return f"[{self.tokenType}: {self.value}] {loc}"


# since last version, added NaNi to handle comments, and readWord for nromal words (lanakong maisip na funcname haha)
class Lexer:
    def __init__(self, line, lineNum=1):
        self.line = line.rstrip("\n")   #remove trailing newline character on the right
        self.length = len(self.line)
        self.i = 0                      #pointer when scanning characters
        self.lineNum = lineNum          #if there's an error, this gives the line where it is

    def createTokens(self):
        words = []
        while self.i < self.length:     
            #split line into words, if there's a space, ignore/continue, then break  if comment
            #words and the starting index are given here
            # 1 -  Make a list of pairs of word and their starting column
            ch = self.line[self.i]

            if ch.isspace():
                self.i += 1
                continue

            startCol = self.i

            # Single-line comment (BTW)
            if self.NaNi().upper() == "BTW":
                break

            # YARN literal
            if ch == '"':
                val = self.YarnGetto()
                words.append((val, startCol))
                continue

            # Normal word
            word = self.readWord()
            words.append((word, startCol))

        # 2 we will go through the list to make tokens down here

        tokens = []
        idx = 0

        while idx < len(words):
            val, col = words[idx]
            up = val.upper()

            # For 3-word operators/keywords, look at the 2 tokens after it 
            if idx + 2 < len(words):
                three = f"{words[idx][0]} {words[idx+1][0]} {words[idx+2][0]}".upper()
                if three in MULTI_KEYWORDS:
                    tokens.append(Token(LC_KEYWORD, three, self.lineNum, col))
                    idx += 3
                    continue
                if three in MULTI_OPERATORS:
                    tokens.append(Token(LC_OPERATOR, three, self.lineNum, col))
                    idx += 3
                    continue

            # For 2-word opertors/keywords, look at the token after it
            if idx + 1 < len(words):
                two = f"{words[idx][0]} {words[idx+1][0]}".upper()
                if two in MULTI_KEYWORDS:
                    tokens.append(Token(LC_KEYWORD, two, self.lineNum, col))
                    idx += 2
                    continue
                if two in MULTI_OPERATORS:
                    tokens.append(Token(LC_OPERATOR, two, self.lineNum, col))
                    idx += 2
                    continue

            # single tokens
            if up in KEYWORDS:
                tokens.append(Token(LC_KEYWORD, up, self.lineNum, col))
            elif up in OPERATORS:
                tokens.append(Token(LC_OPERATOR, up, self.lineNum, col))
            elif up in TYPES:
                tokens.append(Token(LC_TYPE, up, self.lineNum, col))
            elif up in TROOF:
                tokens.append(Token(LC_TROOF_LIT, up, self.lineNum, col))
            elif self.AGaAru(val):
                tokens.append(Token(LC_NUMBAR_LIT, val, self.lineNum, col))
            elif self.ANai(val):
                tokens.append(Token(LC_NUMBR_LIT, val, self.lineNum, col))
            elif val.startswith('"') and val.endswith('"'):
                tokens.append(Token(LC_YARN_LIT, val, self.lineNum, col))
            elif self.IdentifierDa(val):
                tokens.append(Token(LC_IDENTIFIER, val, self.lineNum, col))
            else:
                tokens.append(Token(LC_UNKNOWN, val, self.lineNum, col))

            idx += 1

        return tokens


    # helper functions for creating tokens
    # for comments
    def NaNi(self):
        j = self.i
        while j < self.length and not self.line[j].isspace():
            j += 1
        return self.line[self.i:j]

    #read regular word, (ya know, IDENTIFIER, KEYWORD, OPERATOR... ) until may space 
    def readWord(self):
        start = self.i
        while self.i < self.length and not self.line[self.i].isspace():
            self.i += 1
        return self.line[start:self.i]
    

    # for processing strings, read until closing " is found
    def YarnGetto(self):
        start = self.i
        self.i += 1
        while self.i < self.length:
            if self.line[self.i] == '"':
                self.i += 1
                break
            self.i += 1
        return self.line[start:self.i]

    #check if it's NUMBR, just used isdigit and the condition of - to include negativity
    def ANai(self, t):
        if t.startswith('-'):
            t = t[1:]
        return t.isdigit()
    
    #check if it's NUMBAR, if more than one ., not a NUMBAR
    def AGaAru(self, t):
        if t.startswith('-'):
            t = t[1:]
        parts = t.split('.')
        return len(parts) == 2 and all(p.isdigit() for p in parts)


    #check if t is an identifier (starts with either _ or a letter, then followed by number/letter/_)
    def IdentifierDa(self, t):
        return t and (t[0].isalpha() or t[0] == "_") and all(
            ch.isalnum() or ch == "_" for ch in t[1:]
        )
