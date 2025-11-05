# REGULAR EXPRESSIONS (WILL CHECK IF THE INPUT IS WITHIN THESE)
NUMBR = '0123456789'
TROOF = ("WIN" , "FAIL")
TYPES = ("NUMBR", "NUMBAR", "YARN", "TROOF", "NOOB")
KEYWORDS = ("VISIBLE", "BTW", "GIMMEH", "HAI", "I HAS A") #not all yet, just trying some. pretty sensitive to whitespaces still
OPERATORS = ("SUM OF", "DIFF OF", "BIGGR OF", "NOT", "ANY OF", "DIFFRINT")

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
        words = self.line.split()

        for w in words:
            if w in KEYWORDS:
                tokens.append(Token(LC_KEYWORD, w))
            elif w in OPERATORS:
                tokens.append(Token(LC_OPERATOR, w))
            elif w in TYPES:
                tokens.append(Token(LC_TYPE, w))
            elif w.isdigit():  # simply check for integers instead
                tokens.append(Token(LC_NUMBR_LIT, w))
            elif self.AWaArimasuKa(w):
                tokens.append(Token(LC_NUMBAR_LIT, w))
            elif self.YarnDa(w):
                tokens.append(Token(LC_YARN_LIT, w))
            elif w in TROOF:
                tokens.append(Token(LC_TROOF_LIT, w))
            elif self.IdentifierDa(w) and w not in KEYWORDS and w not in TYPES: 
                tokens.append(Token(LC_IDENTIFIER, w))


        return tokens




    # placeholder function name to determine the token types 
    def AWaArimasuKa(self, token): #determines if NUMBR or NUMBAR by checking the token from the split line by checking if there is a .
        if token.replace('.', '', 1).isdigit():
            return True
        return False

    def YarnDa(self, token): #determines if YARN by checking the existence of "" at the beginning and end
        if len(token) >= 2 and token[0] == '"' and token[-1] == '"':
            return True
        return False

    def IdentifierDa(self, token):
        if not (token[0].isalpha() or token[0] == "_"): #must start with a letter or _
            return False
        for ch in token[1:]:                    #for second character onwards, must be either number or letter or _
            if not (ch.isalnum() or ch == "_"):
                return False

        return True
