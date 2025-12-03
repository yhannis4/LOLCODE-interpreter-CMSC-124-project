import LAnalyzerTokenNLexer as lx
from LNodes import *
from LEvaluator import SymbolTable

class ParserError(Exception):
    pass

class Parser:
    def __init__(self, tokens, symbol_table):
        self.tokens = tokens
        self.symbol_table = symbol_table
        self.token_idx = -1
        self.current_token = None
        self.advance()

    def advance(self):
        self.token_idx += 1
        self.current_token = (
            self.tokens[self.token_idx]
            if self.token_idx < len(self.tokens)
            else None
        )
        return self.current_token

    def parse(self):
        return self.statement()

    def statement(self):
        tok = self.current_token

        if tok is None:
            return None


        if tok.tokenType == lx.LC_KEYWORD and tok.value == "BTW":
            # skip tokens until end
            while self.current_token:
                self.advance()
            return None

        if tok.tokenType == lx.LC_KEYWORD and tok.value == "HAI":
            keyword_tok = tok
            self.advance()

            # Optional version number (Kya nagfafail ung run naten, kase nilagyan kong need ng ver number mb)
            if self.current_token and self.current_token.tokenType in (lx.LC_NUMBR_LIT, lx.LC_NUMBAR_LIT):
                version_tok = self.current_token
                self.advance()
            else:
                # default version
                class FakeVersion:
                    value = "1.2"
                version_tok = FakeVersion()

            return ProgramStartNode(keyword_tok, version_tok)


        # KTHXBYE
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "KTHXBYE":
            kw = tok
            self.advance()
            return ProgramEndNode(kw)
        
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "WAZZUP":
            self.advance()
            body = []
            while self.current_token and \
                  not (self.current_token.tokenType == lx.LC_KEYWORD and 
                       self.current_token.value == "BUHBYE"):

                stmt = self.statement()
                if stmt:
                    body.append(stmt)

            if not self.current_token:
                raise ParserError("Expected BUHBYE to close WAZZUP block")

            self.advance()  # consume BUHBYE
            return WazzupBlockNode(body)

        # GIMMEH
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "GIMMEH":
            kw = tok
            self.advance()
            ident = self.current_token
            self.advance()
            return GimmehNode(kw, ident)

        # VISIBLE
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "VISIBLE":
            kw = tok
            self.advance()
            expr = self.expr()
            return VisibleNode(kw, expr)


        if tok.tokenType == lx.LC_KEYWORD and tok.value == "WAZZUP":
            return self.parse_wazzup()


        # I HAS A
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "I HAS A":
            kw = tok
            self.advance()
            ident = self.current_token
            self.advance()
            init = None
            if self.current_token and self.current_token.value == "ITZ":
                self.advance()
                init = self.expr()

            return DeclarationNode(kw, ident, init)


        # Assignment
        if tok.tokenType == lx.LC_IDENTIFIER:
            ident = tok
            self.advance()
            if self.current_token and self.current_token.value == "R":
                self.advance()
                expr = self.expr()
                return AssignmentNode(ident, expr)
            return IdentifierNode(ident)

        return self.expr()

        
    def parse_wazzup(self):
        self.advance()

        declarations = []

        while self.current_token and self.current_token.value != "BUHBYE":
            stmt = self.statement()
            if not isinstance(stmt, DeclarationNode):
                raise ParserError("Only variable declarations allowed inside WAZZUP")
            declarations.append(stmt)

        if not self.current_token:
            raise ParserError("Missing BUHBYE at end of WAZZUP")

        self.advance()  # consume BUHBYE

        return WazzupNode(declarations)

    
 



    def expr(self):
        tok = self.current_token
        if tok is None:
            return None

        op = tok.value

        # Multi-operand operators: ANY OF, ALL OF, SMOOSH
        if op in ("ANY OF", "ALL OF", "SMOOSH"):
            op_tok = tok
            self.advance()

            operands = [self.expr()]

            while self.current_token and self.current_token.value == "AN":
                self.advance()
                operands.append(self.expr())

            # MKAY handling-
            if op == "SMOOSH":
                # SMOOSH requires MKAY
                if not (self.current_token and self.current_token.value == "MKAY"):
                    raise ParserError("Expected MKAY to close SMOOSH")
                self.advance()  # consume MKAY
            else:
                # ANY OF / ALL OF: MKAY optional
                if self.current_token and self.current_token.value == "MKAY":
                    self.advance()

            return SmooshNode(op_tok, operands)



        # NOT
        if op == "NOT":
            op_tok = tok
            self.advance()
            right = self.expr()
            return BinOpNode(op_tok, None, None, right)

        # Binary ops
        if tok.tokenType == lx.LC_OPERATOR:
            op_tok = tok
            self.advance()
            left = self.expr()
            if self.current_token.value != "AN":
                raise ParserError(f"Expected AN after {op_tok.value}")
            an_tok = self.current_token
            self.advance()
            right = self.expr()
            return BinOpNode(op_tok, left, an_tok, right)

        # Literal numbers
        if tok.tokenType in (lx.LC_NUMBR_LIT, lx.LC_NUMBAR_LIT):
            self.advance()
            return NumberNode(tok)

        if tok.tokenType == lx.LC_TROOF_LIT:
            self.advance()
            return TroofNode(tok)

        if tok.tokenType == lx.LC_YARN_LIT:
            self.advance()
            return YarnNode(tok)

        if tok.tokenType == lx.LC_IDENTIFIER:
            self.advance()
            return IdentifierNode(tok)
        
        # HOW IZ I
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "HOW IZ I":
            return self.function_def()

        # I IZ
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "I IZ":
            return self.function_call()

        # FOUND YR
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "FOUND YR":
            keyword_tok = tok
            self.advance()
            expr = self.expr()
            return ReturnNode(keyword_tok, expr)


        raise ParserError(f"Unexpected token {tok.value}")
    
    def function_def(self):
        keyword_tok = self.current_token
        self.advance()

        # Get function name
        if not self.current_token or self.current_token.tokenType != lx.LC_IDENTIFIER:
            raise ParserError("Expected function name after HOW IZ I")

        name_tok = self.current_token
        self.advance()

        # Parse parameters
        params = []
        while self.current_token and self.current_token.value == "YR":
            self.advance()
            if not self.current_token or self.current_token.tokenType != lx.LC_IDENTIFIER:
                raise ParserError("Expected parameter name after YR")

            params.append(self.current_token)
            self.advance()

            # Check for AN (between parameters)
            if self.current_token and self.current_token.value == "AN":
                self.advance()

        return FunctionDefNode(keyword_tok, name_tok, params, [])

    def function_call(self):
        keyword_tok = self.current_token
        self.advance()

        # Get function name
        if not self.current_token or self.current_token.tokenType != lx.LC_IDENTIFIER:
            raise ParserError("Expected function name after I IZ")

        name_tok = self.current_token
        self.advance()

        # Parse arguments
        args = []
        while self.current_token and self.current_token.value == "YR":
            self.advance()
            args.append(self.expr())

            # Check for AN (between arguments)
            if self.current_token and self.current_token.value == "AN":
                self.advance()

        # Expect MKAY at the end
        if self.current_token and self.current_token.value == "MKAY":
            self.advance()

        return FunctionCallNode(keyword_tok, name_tok, args)
