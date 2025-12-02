# Node classes for AST 
# (I added more nodes for the keywords, dagdag lang dun sa math operations and stuff)
# Progstart and end nodes are pretty arbitrary, I just want them to not be recognized as errors 
# when parsing


class ProgramStartNode:
    def __init__(self, keyword_tok, version_tok):
        self.keyword_tok = keyword_tok
        self.version_tok = version_tok
    def __repr__(self):
        return f"[PROGRAM_START version={self.version_tok.value}]"

class ProgramEndNode:
    def __init__(self, keyword_tok):
        self.keyword_tok = keyword_tok
    def __repr__(self):
        return "[PROGRAM_END]"

class NumberNode:
    def __init__(self, token):
        self.token = token
    def __repr__(self):
        return f"{self.token.value}"

class YarnNode:
    def __init__(self, token):
        self.token = token
    def __repr__(self):
        return f"{self.token.value}"

class TroofNode:
    def __init__(self, token):
        self.token = token
    def __repr__(self):
        return f"{self.token.value}"

class IdentifierNode:
    def __init__(self, token):
        self.token = token
    def __repr__(self):
        return f"{self.token.value}"

class BinOpNode:
    def __init__(self, op_token, left_node, an_token, right_node):
        self.op_token = op_token
        self.left_node = left_node
        self.an_token = an_token
        self.right_node = right_node
    def __repr__(self):
        return f"[{self.op_token.value}, {self.left_node}, {self.an_token.value if self.an_token else None}, {self.right_node}]"

class SmooshNode:
    def __init__(self, op_token, operands):
        self.op_token = op_token
        self.operands = operands
    def __repr__(self):
        return f"[{self.op_token.value} {', '.join(map(str, self.operands))}]"

class VisibleNode:
    def __init__(self, keyword_tok, expr_node):
        self.keyword_tok = keyword_tok
        self.expr_node = expr_node
    def __repr__(self):
        return f"[VISIBLE {self.expr_node}]"

class GimmehNode:
    def __init__(self, keyword_tok, identifier_tok):
        self.keyword_tok = keyword_tok
        self.identifier_tok = identifier_tok
    def __repr__(self):
        return f"[GIMMEH {self.identifier_tok.value}]"

class DeclarationNode:
    def __init__(self, keyword_tok, identifier_tok, init_expr=None):
        self.keyword_tok = keyword_tok
        self.identifier_tok = identifier_tok
        self.init_expr = init_expr
    def __repr__(self):
        return f"[DECL {self.identifier_tok.value} ITZ {self.init_expr}]"

class AssignmentNode:
    def __init__(self, identifier_tok, value_expr):
        self.identifier_tok = identifier_tok
        self.value_expr = value_expr
    def __repr__(self):
        return f"[ASSIGN {self.identifier_tok.value} R {self.value_expr}]"

class WazzupNode:
    def __init__(self, declarations):
        self.declarations = declarations
    def __repr__(self):
        return f"[WAZZUP {self.declarations}]"

