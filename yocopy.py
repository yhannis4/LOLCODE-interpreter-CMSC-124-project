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
    print(idx,tokens[idx+1]['value'])
    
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

    # while idx < len(tokens):
    token = tokens[idx]


    if(token['type'] in ['STRING_LITERAL', 'INT_LITERAL', 'FLOAT_LITERAL', 'BOOLEAN', 'IDENTIFIER'] or
        (token['type'] == 'KEYWORD' and token['value'] in ['SUM OF', 'DIFF OF', 'PRODUKT OF', 'QUOSHUNT OF', 'MOD OF', 'BIGGR OF', 'SMALLR OF', 'BOTH SAEM', 'DIFFRINT', 'BOTH OF', 'EITHER OF', 'WON OF', 'NOT'])):

        idx, expr = parse_expression(idx)
        if expr:
            expressions.append(expr)
           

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
    
    print(idx)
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


def analyze_semantics(ast):
    
    semantic_errors = []
    
    def analyze_node(node):
        if isinstance(node, dict):
            if node['type'] == 'VAR_DECL': 
                #Check symbol table if variable is already declared
                var_name = node['var']
                if var_name in symbol_table and symbol_table[var_name].get('declared', False):
                    semantic_errors.append(f"Variable '{var_name}' already declared")
                else:
                    symbol_table[var_name] = {'type': 'NOOB', 'value': None, 'declared': True}
            
            elif node['type'] == 'ASSIGNMENT':
                
                var_name = node['var']
                if var_name not in symbol_table:
                    semantic_errors.append(f"Variable '{var_name}' not declared")
            
            elif node['type'] == 'IDENTIFIER':
                # Check if identifier exists in expressions
                if node['name'] not in symbol_table:
                    semantic_errors.append(f"Undefined variable '{node['name']}'")
            
            elif node['type'] == 'IF_STMT':
                for stmt in node['if_block']:
                    analyze_node(stmt)
                for stmt in node['else_block']:
                    analyze_node(stmt)
            
            elif node['type'] in ['ARITHMETIC_OP', 'COMPARISON_OP', 'BOOLEAN_OP']:
        
                if 'left' in node:
                    analyze_node(node['left'])
                if 'right' in node:
                    analyze_node(node['right'])
                if 'operands' in node:
                    for operand in node['operands']:
                        analyze_node(operand)
            
            elif node['type'] == 'VISIBLE':
                for expr in node['exprs']:
                    analyze_node(expr)
            
            elif node['type'] == 'EXPR_STMT':
                analyze_node(node['expr'])
        
        elif isinstance(node, list):
            for item in node: #dig deeper into the actual dict stored
                analyze_node(item)
    
    analyze_node(ast) #call to start
    return semantic_errors

def execute_ast(ast):
   
    global it_value, symbol_table, output_lines
    output_lines = []
    
    def execute_node_recursive(node):
        if isinstance(node, dict):
            execute_node(node)
        elif isinstance(node, list):
            for item in node:
                execute_node_recursive(item)
    
    execute_node_recursive(ast)
    return output_lines

def execute_node(node):
    
    global it_value
    
    try:
        if node['type'] == 'VARDEC':
            var_name = node['var']
            if node['expr']:
                value = evaluate_expression(node['expr'])
                symbol_table[var_name] = {
                    'type': get_value_type(value),
                    'value': value,
                    'declared': True
                }
            else:
                symbol_table[var_name] = {'type': 'NOOB', 'value': None, 'declared': True}
        
        elif node['type'] == 'ASSIGNMENT':
            var_name = node['var']
            value = evaluate_expression(node['expr'])
            if var_name in symbol_table:
                symbol_table[var_name] = {
                    'type': get_value_type(value),
                    'value': value,
                    'declared': True
                }
            else:
                parse_errors.append(f"Assignment to undeclared variable '{var_name}'")
        
        elif node['type'] == 'VISIBLE':
            output_parts = []
            for expr in node['exprs']:
                value = evaluate_expression(expr)
                output_parts.append(str(value))
            output_line = ' '.join(output_parts)
            output_lines.append(output_line)
            print(output_line)  # Also print to console
        
        elif node['type'] == 'IF_STMT':
            # For now, just execute if block (simplified)
            condition = True  # Simplified - should evaluate IT
            if condition:
                for stmt in node['if_block']:
                    execute_node(stmt)
            else:
                for stmt in node['else_block']:
                    execute_node(stmt)
        
        elif node['type'] == 'EXPR_STMT':
            # Evaluate expression and store in IT
            it_value = evaluate_expression(node['expr'])
    
    except Exception as e:
        parse_errors.append(f"Runtime error: {str(e)}")

def evaluate_expression(expr):
    """Evaluate an expression and return its value"""
    if expr['type'] == 'LITERAL':
        return convert_literal(expr['value'], expr['data_type'])
    
    elif expr['type'] == 'IDENTIFIER':
        var_name = expr['name']
        if var_name in symbol_table:
            return symbol_table[var_name]['value']
        else:
            parse_errors.append(f"Undefined variable '{var_name}'")
            return None
    
    elif expr['type'] == 'ARITHMETIC_OP':
        left_val = evaluate_expression(expr['left'])
        right_val = evaluate_expression(expr['right'])
        
        if left_val is None or right_val is None:
            return None
        
        # Convert to numbers for arithmetic
        left_num = convert_to_number(left_val)
        right_num = convert_to_number(right_val)
        
        if left_num is None or right_num is None:
            parse_errors.append("Arithmetic operation on non-numeric values")
            return None
        
        op = expr['operator']
        if op == 'SUM OF':
            return left_num + right_num
        elif op == 'DIFF OF':
            return left_num - right_num
        elif op == 'PRODUKT OF':
            return left_num * right_num
        elif op == 'QUOSHUNT OF':
            if right_num == 0:
                parse_errors.append("Division by zero")
                return None
            return left_num / right_num
        elif op == 'MOD OF':
            if right_num == 0:
                parse_errors.append("Modulo by zero")
                return None
            return left_num % right_num
        elif op == 'BIGGR OF':
            return max(left_num, right_num)
        elif op == 'SMALLR OF':
            return min(left_num, right_num)
    
    elif expr['type'] == 'COMPARISON_OP':
        left_val = evaluate_expression(expr['left'])
        right_val = evaluate_expression(expr['right'])
        
        if left_val is None or right_val is None:
            return None
        
        op = expr['operator']
        if op == 'BOTH SAEM':
            return left_val == right_val
        elif op == 'DIFFRINT':
            return left_val != right_val
    
    elif expr['type'] == 'BOOLEAN_OP':
        op = expr['operator']
        if op == 'NOT':
            operand_val = evaluate_expression(expr['operands'][0])
            if operand_val is None:
                return None
            return not convert_to_boolean(operand_val)
        else:
            left_val = evaluate_expression(expr['operands'][0])
            right_val = evaluate_expression(expr['operands'][1])
            
            if left_val is None or right_val is None:
                return None
            
            left_bool = convert_to_boolean(left_val)
            right_bool = convert_to_boolean(right_val)
            
            if op == 'BOTH OF':
                return left_bool and right_bool
            elif op == 'EITHER OF':
                return left_bool or right_bool
            elif op == 'WON OF':
                return left_bool != right_bool
    
    return None

def convert_literal(value, data_type): #turn into python values
    
    if data_type == 'STRING_LITERAL':
        return value[1:-1]  # Remove quotes
    elif data_type == 'INT_LITERAL':
        return int(value)
    elif data_type == 'FLOAT_LITERAL':
        return float(value)
    elif data_type == 'BOOLEAN':
        return value == 'WIN'
    return value

def convert_to_number(value): #use actual python numbers
    
    if isinstance(value, (int, float)):
        return value
    elif isinstance(value, str):
        try:
            if '.' in value:
                return float(value)
            else:
                return int(value)
        except ValueError:
            return None
    elif isinstance(value, bool):
        return 1 if value else 0
    return None

def convert_to_boolean(value):
    
    if isinstance(value, bool):
        return value
    elif isinstance(value, (int, float)):
        return value != 0
    elif isinstance(value, str):
        return value != "" and value.lower() != "fail"
    return False

def get_value_type(value):
    
    if value is None:
        return 'NOOB'
    elif isinstance(value, bool):
        return 'TROOF'
    elif isinstance(value, int):
        return 'NUMBR'
    elif isinstance(value, float):
        return 'NUMBAR'
    elif isinstance(value, str):
        return 'YARN'
    return 'NOOB'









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

    semantic_errors = analyze_semantics(ast)
    if semantic_errors:
        print("\n=== SEMANTIC ERRORS ===")
        for error in semantic_errors:
            print(f"  {error}")
        return None
    print("Finished semantic analysis.\n")

    print("\n=========Executing============\n")
    output = execute_ast(ast)

    # for line in output:
    #     print(line)
    
    print("\n==============================\n")

    display_results(ast, errors, tokens)



main()