"""
Lexical analyzer for LOLCode.
"""
import re
from datatype import *

TOKEN_RE = re.compile(r'''
    "(?:[^"\\]|\\.)*"        |   # pattern for YARN types, anything that is enclosed within double quotes
    [^\s]+                       # everything else (keywords etc.)
''', re.VERBOSE)  #make it verbose to make pattern writing easier lol, ang gulo for me pag nde t-t

def tokenize_line(line):

    line = line.rstrip('\n')

    raw_tokens = TOKEN_RE.findall(line) #initial
    tokens = []      # final , processed tokens just in case
    idx = 0

    while idx < len(raw_tokens):
        tokn = raw_tokens[idx]
        #detect BTW as standalone token
        if tokn == 'BTW':
            #everything after this in same line is a comment so we break
            break
        tokens.append(tokn)
        idx += 1
    return tokens

def parse_literal_token(tokn):

    # YARN
    if len(tokn) >= 2 and tokn[0] == '"' and tokn[-1] == '"':
        # simple unescape of \" and \\ for safety
        inner = tokn[1:-1].encode('utf-8').decode('unicode_escape')
        return make_yarn(inner)
    
    # TROOF
    if tokn == "WIN":
        return make_troof(True)
    if tokn == "FAIL":
        return make_troof(False)
    
    # NOOB
    if tokn == "NOOB":
        return make_noob()
    

    # NUMBAR
    if re.fullmatch(r'-?\d+\.\d+', tokn):
        return make_numbar(float(tokn))
    # NUMBR
    if re.fullmatch(r'-?\d+', tokn):
        return make_numbr(int(tokn))
    return None