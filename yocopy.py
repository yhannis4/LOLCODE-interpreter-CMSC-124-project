import re

# Single tokens array that stores everything
tokens = []
parse_errors = []
symbol_table = {}

# Token types
KEYWORDS = {
    'HAI', 'KTHXBYE','I HAS A', 'ITZ', 'R', 'IS NOW A',
    'VISIBLE', 'GIMMEH', 'SUM OF', 'DIFF OF', 'PRODUKT OF', 'QUOSHUNT OF', 
    'MOD OF', 'BIGGR OF', 'SMALLR OF', 'BOTH OF', 'EITHER OF', 'WON OF',
    'NOT', 'ALL OF', 'ANY OF', 'BOTH SAEM', 'DIFFRINT', 'MAEK', 'A',
    'O RLY?', 'YA RLY', 'MEBBE', 'NO WAI', 'OIC', 'WTF?', 'OMG', 'OMGWTF',
    'GTFO', 'IM IN YR', 'IM OUTTA YR', 'UPPIN', 'NERFIN', 'TIL', 'WILE',
    'HOW IZ I', 'YR', 'AN', 'MKAY', 'IF U SAY SO', 'FOUND YR', 'I IZ'
}

TYPES = {
    'NOOB', 'NUMBR', 'NUMBAR', 'YARN', 'TROOF'
}

BOOLEANS = {
    'WIN', 'FAIL'
}

def tokenize(code):
 
    global tokens
    tokens = []
    
    lines = code.strip().split('\n') #split the lines by \n
    line_num = 0 
    in_multiline_comment = False #handling OBTW and TLDR
    
    for line in lines: 
        line_num += 1
        line = line.strip() #remove trailing and leading whitespaces
        pos = 0
        
        while pos < len(line):

            if line[pos].isspace():
                pos += 1
                continue
            
            if in_multiline_comment:
                if line[pos:].startswith('TLDR'):
                    tokens.append({'type': 'KEYWORD', 'value': 'TLDR', 'line': line_num, 'pos': pos})
                    pos += 4
                    in_multiline_comment = False
                else:
                    pos = len(line)
                continue
            
            #comments
            if line[pos:].startswith('BTW'):
                break
            
            #Multi-line comment start
            if line[pos:].startswith('OBTW'):
                tokens.append({'type': 'KEYWORD', 'value': 'OBTW', 'line': line_num, 'pos': pos})
                pos += 4
                in_multiline_comment = True
                continue
            
            matched = False
            
            #start matching from keyword set
            for keyword in sorted(KEYWORDS, key=len, reverse=True):
                if line[pos:].startswith(keyword):
                    tokens.append({'type': 'KEYWORD', 'value': keyword, 'line': line_num, 'pos': pos})
                    pos += len(keyword)
                    matched = True
                    break
            
            if matched:
                continue
            
            #match types
            for type_word in TYPES:
                if line[pos:].startswith(type_word):
                    tokens.append({'type': 'TYPE', 'value': type_word, 'line': line_num, 'pos': pos})
                    pos += len(type_word)
                    matched = True
                    break
            
            if matched:
                continue
            
            #Match booleans
            for bool_val in BOOLEANS:
                if line[pos:].startswith(bool_val):
                    tokens.append({'type': 'BOOLEAN', 'value': bool_val, 'line': line_num, 'pos': pos})
                    pos += len(bool_val)
                    matched = True
                    break
            
            if matched:
                continue
            
            # String literals
            if line[pos] == '"':
                end_quote = line.find('"', pos + 1)
                if end_quote != -1:
                    string_val = line[pos:end_quote + 1]
                    tokens.append({'type': 'STRING_LITERAL', 'value': string_val, 'line': line_num, 'pos': pos})
                    pos = end_quote + 1
                    matched = True
            
            if matched:
                continue
            
            # Number literals (float)
            float_match = re.match(r'-?\d+\.\d+', line[pos:])
            if float_match:
                tokens.append({'type': 'NUMBAR_LITERAL', 'value': float_match.group(), 'line': line_num, 'pos': pos})
                pos += len(float_match.group())
                matched = True
            
            if matched:
                continue
            
            # Number literals (int)
            int_match = re.match(r'-?\d+', line[pos:])
            if int_match:
                tokens.append({'type': 'NUMBR_LITERAL', 'value': int_match.group(), 'line': line_num, 'pos': pos})
                pos += len(int_match.group())
                matched = True
            
            if matched:
                continue
            
            # Identifiers (variables)
            ident_match = re.match(r'[a-zA-Z][a-zA-Z0-9_]*', line[pos:])
            if ident_match:
                ident = ident_match.group()
                tokens.append({'type': 'IDENTIFIER', 'value': ident, 'line': line_num, 'pos': pos})
                pos += len(ident)
                matched = True
            
            if matched:
                continue
            
            # Single character operators
            if line[pos] in ['+', ',', '!']:
                tokens.append({'type': 'OPERATOR', 'value': line[pos], 'line': line_num, 'pos': pos})
                pos += 1
                continue
            
            # Unknown character
            parse_errors.append(f"Unknown character at line {line_num}, position {pos}: '{line[pos]}'")
            pos += 1
    
    return tokens

def parse_program(start_idx):

    idx = start_idx
    
    # Check HAI
    if idx >= len(tokens) or tokens[idx]['value'] != 'HAI':
        parse_errors.append("Program must start with HAI")
        return idx, None
    
    idx += 1
    ast = []


    statements = []

    print(tokens)
    
    # while idx < len(tokens) and tokens[idx]['value'] != 'KTHXBYE':

        # if (tokens[idx]['value'] == 'I HAS A'):
        #     idx, value = parse_variable_declarations(idx)
        # elif (tokens[idx]['value'] == 'VISIBLE'):
        #     idx, value = parse_visible_statement(idx)
        
        # elif (tokens[idx]['type'] == 'IDENTIFIER'):
        #     idx, value = parse_expression(idx)
        # elif value is None:
        #     idx, value = parse_statements(idx)
        # else:
        #     return idx, None

    idx, value = parse_statements(idx)
    statements.append(value)
    ast.extend(statements)
    
    # Check KTHXBYE
    if idx >= len(tokens) or tokens[idx]['value'] != 'KTHXBYE':
        parse_errors.append("Program must end with KTHXBYE")
        return idx, ast
    
    idx += 1
    
    return idx, ast

def parse_variable_declarations(start_idx):
    """variable_declarations : (I HAS A IDENTIFIER [ITZ expression])+"""
    idx = start_idx
    declarations = []

    while idx < len(tokens) and tokens[idx]['value'] == 'I HAS A':
        idx += 1  # I HAS A
        
        # Get variable name
        if idx >= len(tokens) or tokens[idx]['type'] != 'IDENTIFIER':
            parse_errors.append("Expected variable name after I HAS A")
            break
        
        var_name = tokens[idx]['value']
        symbol_table[var_name] = {'type': 'NOOB', 'value': None}
        idx += 1
        
        # Optional initialization
        if idx < len(tokens) and tokens[idx]['value'] == 'ITZ':
            idx += 1  # ITZ
            idx, expr = parse_expression(idx)
            if expr:
                declarations.append({'type': 'VARDEC', 'var': var_name, 'expr': expr})
        else:
            declarations.append({'type': 'VARDEC', 'var': var_name, 'expr': None})
    
    return idx, declarations

def parse_statements(start_idx):
    """statements : statement*"""
    idx = start_idx
    statements = []
    
    while idx < len(tokens) and tokens[idx]['value'] != 'KTHXBYE':
        idx, stmt = parse_statement(idx)
        if stmt:
            statements.append(stmt)
        else:
            break
    
    return idx, statements

def parse_statement(start_idx):
    """statement : visible_statement | assignment | if_statement | expression"""
    idx = start_idx
    
    if idx >= len(tokens):
        return idx, None
    
    token_val = tokens[idx]['value']

    print(idx,token_val)
    
    if token_val == 'VISIBLE':
        return parse_visible_statement(idx)
    elif token_val == 'I HAS A':
        return parse_variable_declarations(idx)
    elif token_val == 'O RLY?':
        return parse_if_statement(idx)
    elif tokens[idx]['type'] == 'IDENTIFIER' and idx + 1 < len(tokens) and tokens[idx + 1]['value'] == 'R':
        return parse_assignment(idx)
    else:
        # Try expression
        idx, expr = parse_expression(idx)
        if expr:
            return idx, {'type': 'EXPRESSION', 'expr': expr}
        return idx, None

def parse_visible_statement(start_idx):
    """visible_statement : VISIBLE expression+"""
    idx = start_idx + 1  # Skip VISIBLE
    expressions = []
    
    while idx < len(tokens) and tokens[idx]['value'] not in ['KTHXBYE', 'O RLY?', 'VISIBLE', 'I HAS A']:
        idx, expr = parse_expression(idx)
        if expr:
            expressions.append(expr)
        else:
            break
    
    if expressions:
        return idx, {'type': 'VISIBLE', 'exprs': expressions}
    else:
        parse_errors.append("VISIBLE requires at least one expression")
        return idx, None

def parse_assignment(start_idx):
    """assignment : IDENTIFIER R expression"""
    idx = start_idx
    var_name = tokens[idx]['value']
    idx += 2  # Skip IDENTIFIER and R
    
    idx, expr = parse_expression(idx)
    if expr:
        return idx, {'type': 'ASSIGNMENT', 'var': var_name, 'expr': expr}
    else:
        parse_errors.append("Expected expression after R")
        return idx, None

def parse_if_statement(start_idx):
    """if_statement : O RLY? YA RLY statements [NO WAI statements] OIC"""
    idx = start_idx + 1  # Skip O RLY?
    
    if idx >= len(tokens) or tokens[idx]['value'] != 'YA RLY':
        parse_errors.append("Expected YA RLY after O RLY?")
        return idx, None
    idx += 1
    
    # Parse if block
    idx, if_block = parse_statements(idx)
    
    # Parse else block
    else_block = []
    if idx < len(tokens) and tokens[idx]['value'] == 'NO WAI':
        idx += 1
        idx, else_block = parse_statements(idx)
    
    if idx >= len(tokens) or tokens[idx]['value'] != 'OIC':
        parse_errors.append("Expected OIC to end if statement")
        return idx, None
    idx += 1
    
    return idx, {'type': 'IF_STMT', 'if_block': if_block, 'else_block': else_block}

def parse_expression(start_idx):
    """expression : literal | identifier | operation"""
    idx = start_idx
    
    if idx >= len(tokens):
        return idx, None
    
    token = tokens[idx]
    
    # Literals
    if token['type'] in ['STRING_LITERAL', 'NUMBR_LITERAL', 'NUMBAR_LITERAL', 'BOOLEAN']:
        return idx + 1, {'type': 'LITERAL', 'value': token['value'], 'data_type': token['type']}
    
    # Identifiers
    if token['type'] == 'IDENTIFIER':
        return idx + 1, {'type': 'IDENTIFIER', 'name': token['value']}
    
    # Operations
    if token['type'] == 'KEYWORD':
        # Arithmetic operations
        if token['value'] in ['SUM OF', 'DIFF OF', 'PRODUKT OF', 'QUOSHUNT OF', 'MOD OF', 'BIGGR OF', 'SMALLR OF']:
            return parse_arithmetic_op(idx)
        # Comparison operations  
        elif token['value'] in ['BOTH SAEM', 'DIFFRINT']:
            return parse_comparison_op(idx)
        # Boolean operations
        elif token['value'] in ['BOTH OF', 'EITHER OF', 'WON OF', 'NOT']:
            return parse_boolean_op(idx)
    
    return idx, None

def parse_arithmetic_op(start_idx):
    """arithmetic_op : (SUM OF|DIFF OF|...) expression AN expression"""
    idx = start_idx
    op = tokens[idx]['value']
    idx += 1
    
    idx, left = parse_expression(idx)
    if not left:
        parse_errors.append(f"Expected expression after {op}")
        return idx, None
    
    if idx >= len(tokens) or tokens[idx]['value'] != 'AN':
        parse_errors.append(f"Expected AN after first operand in {op}")
        return idx, None
    idx += 1
    
    idx, right = parse_expression(idx)
    if not right:
        parse_errors.append(f"Expected expression after AN in {op}")
        return idx, None
    
    return idx, {
        'type': 'ARITHMETIC_OP',
        'operator': op,
        'left': left,
        'right': right
    }

def parse_comparison_op(start_idx):
    """comparison_op : (BOTH SAEM|DIFFRINT) expression AN expression"""
    idx = start_idx
    op = tokens[idx]['value']
    idx += 1
    
    idx, left = parse_expression(idx)
    if not left:
        parse_errors.append(f"Expected expression after {op}")
        return idx, None
    
    if idx >= len(tokens) or tokens[idx]['value'] != 'AN':
        parse_errors.append(f"Expected AN after first operand in {op}")
        return idx, None
    idx += 1
    
    idx, right = parse_expression(idx)
    if not right:
        parse_errors.append(f"Expected expression after AN in {op}")
        return idx, None
    
    return idx, {
        'type': 'COMPARISON_OP', 
        'operator': op,
        'left': left, 
        'right': right
    }

def parse_boolean_op(start_idx):
    """boolean_op : (BOTH OF|EITHER OF|WON OF) expression AN expression | NOT expression"""
    idx = start_idx
    op = tokens[idx]['value']
    idx += 1
    
    if op == 'NOT':
      
        idx, operand = parse_expression(idx)
        if not operand:
            parse_errors.append("Expected expression after NOT")
            return idx, None
        
        return idx, {
            'type': 'BOOLEAN_OP',
            'operator': 'NOT',
            'operands': [operand]
        }
    else:
      
        idx, left = parse_expression(idx)
        if not left:
            parse_errors.append(f"Expected expression after {op}")
            return idx, None
        
        if idx >= len(tokens) or tokens[idx]['value'] != 'AN':
            parse_errors.append(f"Expected AN after first operand in {op}")
            return idx, None
        idx += 1
        
        idx, right = parse_expression(idx)
        if not right:
            parse_errors.append(f"Expected expression after AN in {op}")
            return idx, None
        
        return idx, {
            'type': 'BOOLEAN_OP',
            'operator': op,
            'operands': [left, right]
        }

def parse_lolcode(code):
    """Main parsing function"""
    global tokens, parse_errors, symbol_table
    
    tokens = []
    parse_errors = []
    symbol_table = {}
    
    tokenize(code)
    
    #Parse
    idx, ast = parse_program(0)
    
    if idx < len(tokens):
        parse_errors.append(f"Unexpected tokens at end: {[t['value'] for t in tokens[idx:]]}")
    
    return ast, parse_errors, tokens

def display_results(ast, errors, tokens):
    print("=== TOKENS ===")
    for i, token in enumerate(tokens):
        print(f"{i:2d}. {token['type']:15} '{token['value']}'")
    
    print("\n=== PARSING ===")
    if errors:
        print("ERRORS:")
        for error in errors:
            print(f"  {error}")
    else:
        print("No parsing errors found")
    
    print("\n=== ABSTRACT SYNTAX TREE ===")
    print("\nhello i am here\n",ast, '\n')
    # z
    
    print(f"\nSymbol Table: {symbol_table}")

#================================


# def semantics_analyzer(ast):

#     semantic_errors = []

#     for node in ast:

#         if node['type'] == 'VARDEC':

#             var_name = node['var']

#             if var_name in symbol_table and symbol_table[var_name].get('declared', False):
#                 semantic_errors.append(f"Variable '{var_name}' already declared")
#             else:
#                 symbol_table[var_name] = {'type': 'NOOB', 'value': None, 'declared': True}

#         elif node['type'] == 'ASSIGNMENT':

#             var_name = node['var']
#             if var_name not in symbol_table:
#                 semantic_errors.append(f"Variable '{var_name}' not declared")
        
#         elif node['type'] == 'IDENTIFIER':
            
#             if node['name'] not in symbol_table:
#                 semantic_errors.append(f"Undefined variable '{node['name']}'")
    
#     return semantic_errors


# def execute_ast(ast):

#     output_lines = []

#     for node in ast:
#         execute_node(node)

#     return output_lines

# def execute_node(node):

#     errors = []
#     outputlines = []

#     try: 
#         if node['type'] == 'VARDEC':
#             var_name = node['var']
#             if node['expr']:
#                 value = evaluate_expression(node['expr'])
#                 symbol_table[var_name] = {
#                     'type': get_value_type(value),
#                     'value': value,
#                     'declared': True
#                 }
#             else: #undeclared type, default noob
#                 symbol_table[var_name] = {'type': 'NOOB', 'value': None, 'declared': True}

#         elif node['type'] == 'ASSIGNMENT':
#             var_name = node['var']
#             value = evaluate_expression(node['expr'])
#             if var_name in symbol_table:
#                 symbol_table[var_name] = {
#                     'type': get_value_type(value),
#                     'value': value,
#                     'declared': True
#                 }
#             else:
#                 errors.append(f"Assignment to undeclared variable '{var_name}'")

#         elif node['type'] == 'VISIBLE':

#             output_parts = []
#             for expr in node['exprs']:
#                 value = evaluate_expression(expr)
#                 output_parts.append(str(value))

#             output_line = ' '.join(output_parts)
#             outputlines.append(output_line)
#             print(output_line)  #Also print to console

#         elif node['type'] == '':
#             # For now, just execute if block (simplified)
#             condition = True  # Simplified - should evaluate IT
#             if condition:
#                 for stmt in node['if_block']:
#                     execute_node(stmt)
#             else:
#                 for stmt in node['else_block']:
#                     execute_node(stmt)









#############################
def main():
    test_code = '''HAI

    I HAS A name ITZ "Alice"
    I HAS A age ITZ 25
    I HAS A height ITZ 5.9
    I HAS A isHot ITZ FAIL


VISIBLE "Hello, " name "!"
VISIBLE "Age: " age

I HAS A result ITZ SUM OF age AN 5
VISIBLE "In 5 years: " result

name R "Bob"
VISIBLE "New name: " name

O RLY?
    YA RLY
        VISIBLE "It's true!"
    NO WAI
        VISIBLE "It's false!"
OIC

KTHXBYE
'''

    print(" TESTING PARSER \n")
    ast, errors, tokens = parse_lolcode(test_code)
    display_results(ast, errors, tokens)

main()