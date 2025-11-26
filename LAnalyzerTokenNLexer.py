# REGULAR EXPRESSIONS (WILL CHECK IF THE INPUT IS WITHIN THESE)
NUMBR = '0123456789'
TROOF = ("WIN" , "FAIL")
TYPES = ("NUMBR", "NUMBAR", "YARN", "TROOF", "NOOB")
KEYWORDS = ("HAI", "KTHXBYE", "WAZZUP", "BUHBYE", "BTW", "OBTW", "TLDR", "ITZ",
            "R", "SMOOSH", "MAEK", "A", "AN", "VISIBLE", "GIMMEH", "MEBBE", "OIC",
            "WTF?", "OMG", "OMGWTF", "UPPIN", "NERFIN", "YR", "TIL", "WILE",
            "GTFO", "MKAY" ) 
MULTI_KEYWORDS = ("I HAS A", "IS NOW A", "O RLY?", "YA RLY?", "NO WAI", "IM IN YR",
            "IM OUTTA YR", "HOW IZ I", "IF U SAY SO", "FOUND YR", "I IZ")
OPERATORS = ("NOT", "DIFFRINT")
MULTI_OPERATORS = ("SUM OF", "DIFF OF", "PRODUKT OF", "QUOSHUNT OF", "MOD OF", 
            "BIGGR OF", "SMALLR OF", "BOTH OF", "EITHER OF", "WON OF", "ANY OF", 
            "ALL OF", "BOTH SAEM")

# TOKEN TYPES
LC_KEYWORD = "KEYWORD"
LC_TYPE = 'TYPE'
LC_IDENTIFIER = 'IDENTIFIER'
LC_NUMBR_LIT = 'NUMBR LITERAL'
LC_NUMBAR_LIT = 'NUMBAR LITERAL'
LC_YARN_LIT = 'YARN LITERAL'
LC_TROOF_LIT = 'TROOF LITERAL'
LC_OPERATOR = 'OPERATOR'


class Token:
    def __init__(self, tokenType, value):
        self.tokenType = tokenType
        self.value = value

    def __repr__(self):
        return f"[{self.tokenType}: {self.value}]"

# LEXER

class Lexer:
    def __init__(self, line):
        self.line = line


    # read through the whole line and making an array of Tokens

    def createTokens(self):
        tokens = []
        words = self.line.strip().split() #remove leading spaces

        i = 0



        while i < len(words):

            # first check the operators and keywords with multiple words by looking at the tokens after it (either next or next 2)
            if i + 2 < len(words) and f"{words[i]} {words[i+1]} {words[i+2]}" in MULTI_KEYWORDS:
                tokens.append(Token(LC_KEYWORD, f"{words[i]} {words[i+1]} {words[i+2]}"))
                i += 3
            elif i + 1 < len(words) and f"{words[i]} {words[i+1]}" in MULTI_KEYWORDS:
                tokens.append(Token(LC_KEYWORD, f"{words[i]} {words[i+1]}"))
                i += 2
            elif i + 2 < len(words) and f"{words[i]} {words[i+1]} {words[i+2]}" in MULTI_OPERATORS:
                tokens.append(Token(LC_OPERATOR, f"{words[i]} {words[i+1]} {words[i+2]}"))
                i += 3
            elif i + 1 < len(words) and f"{words[i]} {words[i+1]}" in MULTI_OPERATORS:
                tokens.append(Token(LC_OPERATOR, f"{words[i]} {words[i+1]}"))
                i += 2


            elif words[i] in KEYWORDS:
                tokens.append(Token(LC_KEYWORD, words[i]))
                i += 1
            elif words[i] in OPERATORS:
                tokens.append(Token(LC_OPERATOR, words[i]))
                i += 1
            elif words[i] in TYPES:
                tokens.append(Token(LC_TYPE, words[i]))
                i += 1
            elif self.ANai(words[i]):  # simply check for integers instead
                tokens.append(Token(LC_NUMBR_LIT, words[i]))
                i += 1
            elif self.AGaAru(words[i]):
                tokens.append(Token(LC_NUMBAR_LIT, words[i]))
                i += 1
            elif words[i] in TROOF:
                tokens.append(Token(LC_TROOF_LIT, words[i]))
                i += 1
            elif words[i].startswith('"'):
                yarnToken, lastIndex = self.YarnGetto(words, i)
                tokens.append(Token(LC_YARN_LIT, yarnToken))
                i = lastIndex + 1
            elif self.IdentifierDa(words[i]):
                tokens.append(Token(LC_IDENTIFIER, words[i]))
                i += 1
            else:
                tokens.append(Token("UNKNOWN", words[i]))
                i += 1


        return tokens




    # placeholder function name to determine the token types 
    def AGaAru(self, token): #determines if NUMBR or NUMBAR by checking the token from the split line by checking if there is a .
        #takes into account - sign
        if token.startswith('-'):
            token = token[1:]
        
        parts = token.split('.')
        if len(parts) != 2:  # must have exactly 1 dot
            return False
        for p in parts:
            if not p.isdigit():
                return False
        return True

    
    def ANai(self, token): # just an isdigit() but checks if there is a - sign
        if token.startswith('-'):
            token = token[1:]

        if token.isdigit():
            return True
        return False

    # collect YARNs (even multiwords) Had to modify because split separates multi word yarns. It returns the combined/whole token and the last index
    def YarnGetto(self, words, startIndex): 
        token = words[startIndex]

        if token[0] != '"':
            return None, startIndex  # not a string

        # if the end of the token is ", then it's a single token
        if token[-1] == '"':
            return token, startIndex

        # multi-word string, just keep adding until the token ending with " is found
        i = startIndex + 1
        while i < len(words):
            token += ' ' + words[i]
            if words[i][-1] == '"':
                break
            i += 1

        return token, i


    def IdentifierDa(self, token):
        if not (token[0].isalpha() or token[0] == "_"): #must start with a letter or _
            return False
        for ch in token[1:]:                    #for second character onwards, must be either number or letter or _
            if not (ch.isalnum() or ch == "_"):
                return False

        return True
