


import re

# =============================================
# TOKEN LIST
# =============================================

VAR_DECL = ("I", "HAS", "A")

TWO_WORD_OPERATORS = {
    ("SUM", "OF"),
    ("DIFF", "OF"),
    ("PRODUKT", "OF"),
    ("QUOSHUNT", "OF"),
    ("MOD", "OF"),
    ("BIGGR", "OF"),
    ("SMALLR", "OF"),
    ("BOTH", "OF"),
    ("EITHER", "OF"),
    ("WON", "OF"),
    ("ALL", "OF"),
    ("ANY", "OF"),
    ("SMOOSH",),  
}

KEYWORDS = {
    "HAI", "KTHXBYE",
    "WAZZUP", "BUHBYE",
    "VISIBLE", "GIMMEH",
    "HOW", "IZ", "YR", "IF", "U", "SAY", "SO", "O", "RLY?", "YA", "RLY",
    "NO", "WAI", "AN"
}


def is_num_literal(lex):
    return re.fullmatch(r"-?\d+(\.\d+)?", lex) is not None #fullmatch is stricter, must be exactly the same
#this pattern accepts pos/negative values and decimals

def single_token(lex):

    if lex == '"':
        return "STRING DELIMITER"

    if lex in {"WIN", "FAIL"}:
        return "LITERAL"

    if is_num_literal(lex):
        return "LITERAL"

    if lex == "ITZ":
        return "ASSIGNMENT KEYWORD"

    if lex == "VISIBLE":
        return "OUTPUT KEYWORD"

    if lex == "GIMMEH":
        return "INPUT KEYWORD"

    if lex in KEYWORDS:
        return "KEYWORD"

    return "IDENTIFIER"


# =============================================
# Tokenizer for lexemes
# =============================================

def d_tokenize(line):

    if "BTW" in line:
        line = line.split("BTW")[0]

    tokens = []
    buf = ""
    in_string = False

    for ch in line:
        if ch == '"':
            if in_string: #entering this if statement means that we are in a string, and 
                if buf:   #the character " is the closing quote
                    tokens.append(buf)
                    buf = ""
                tokens.append('"')
                in_string = False
            else: #for opening quote
                tokens.append('"')
                in_string = True
            continue

        if in_string:
            buf += ch
            continue #move on to next character

        if ch.isspace():
            if buf:
                tokens.append(buf)
                buf = ""
        else:
            buf += ch #no .append() here so we can build a word faster 

    if buf:
        tokens.append(buf)

    return tokens


# =============================================
# function to merge the tokens
# =============================================
def merge(tokens):
    output = []
    i = 0
    n = len(tokens)

    while i < n:

        if i + 2 < n and tokens[i:i+3] == list(VAR_DECL): #check if not out of bounds + tokens match
            output.append(("I HAS A", "VARIABLE DECLARATION"))
            i += 3 #skip to next 

        if i + 1 < n and (tokens[i], tokens[i+1]) in TWO_WORD_OPERATORS: #for SUM OF, DIFF OF, etc.
            op = tokens[i] + " " + tokens[i+1]
            output.append((op, "OPERATOR"))
            i += 2
            continue

        tok = tokens[i]
        tok_type = single_token(tok)
        output.append((tok, tok_type))
        i += 1

    return output

def d_tokenize_file(lines):

    all_tokens = []

    for line in lines:
        raw = d_tokenize(line)
        merged = merge(raw)

        for lex, typ in merged:
            all_tokens.append({
                "lexeme": lex,
                "type": typ
            })

    return all_tokens
