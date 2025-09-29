import re

# CONSTANTS
cpp_keywords = {
    'auto', 'break', 'case', 'char', 'const', 'continue', 'default', 'do', 'double', 'else', 'enum', 'std', 'cout', 'cin', 
    'extern', 'float', 'for', 'goto', 'if', 'inline', 'int', 'long', 'register', 'restrict', 'return', 'main', 'endl', 
    'short', 'signed', 'sizeof', 'static', 'struct', 'switch', 'typedef', 'union', 'unsigned', 'void', 'iostream',
    'volatile', 'while', 'class', 'public', 'private', 'protected', 'virtual', 'friend', 'template', 'typename', 'include'
}

cpp_datatypes = {
    'int', 'short', 'long', 'float', 'double', 'char', 'bool', 'void', 'wchar_t', 
    'signed', 'unsigned', 'long long', 'unsigned long', 'unsigned int', 'void', 
    'unsigned short', 'unsigned char', 'signed char', 'long double', 'string'
}

cpp_operators = {
    '=', '==', '!=', '<', '<=', '>', '>=', '+', '-', '*', '/', '%', '++', '--', '&', '|', '&&', '||', 
    '!', '~', '<<', '>>', '+=', '-=', '*=', '/=', '%=', '<<=', '>>=', '&=', '|=', '^=', '->', '.', '::'
}

# Regex patterns to identify different tokens
token_patterns = {
    'keyword': r'\b(?:' + '|'.join(cpp_keywords) + r')\b',
    'identifier': r'\b[a-zA-Z_][a-zA-Z_0-9]*\b',
    'operator': r'(?:' + '|'.join(re.escape(op) for op in cpp_operators) + r')',
    'literal': r'\b\d+\b',  # int only
    'symbol': r'[{}()\[\];,]',
    'whitespace': r'\s+',
    'comment': r'//.*?$|/\*.*?\*/',
    'string': r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])\''
}


# Compile all the patterns into one regex
master_pattern = re.compile('|'.join(f'(?P<{key}>{pattern})' for key, pattern in token_patterns.items()), re.DOTALL | re.MULTILINE)

def tokenize_cpp_code(code):
    tokens = []
    
    # Use the master pattern to match each token
    for match in re.finditer(master_pattern, code):
        kind = match.lastgroup
        value = match.group(kind)
        
        if kind == 'whitespace' or kind == 'comment':
            continue
        
        tokens.append((kind, value))
    
    ## compounding ops
    i = 0
    while i < len(tokens) - 1:
        if tokens[i][1] == '<' and tokens[i+1][1] == '<':
            tokens[i] = ('operator', '<<')
            del tokens[i+1] 
        
        elif tokens[i][1] == '>' and tokens[i+1][1] == '>':
            tokens[i] = ('operator', '>>')
            del tokens[i+1]
        
        elif tokens[i+1][1] == '=' and tokens[i][1] in ['+', '-', '*', '/', '%']:
            tokens[i] = ('operator', tokens[i][1] + '=')
            del tokens[i+1]
            
        elif tokens[i][1] == "/" and tokens[i+1][1] == "/":
            tokens[i] = ("comment", "//")
            del tokens[i+1]
            
        else:
            i += 1
    
    return tokens

python_code = []
variables = {}
functions = set()

with open('input.cpp', 'r') as file:
    line = file.readline()  # #include <iostream>
    line = file.readline()  # using namespace std;
    line = file.readline()  #
    
    indent_level = 0
    
    while line:
        line = file.readline()
        
        if len(line) == 0 or line[0] == "\n":
            continue
                
        tokens = tokenize_cpp_code(line)
        
        if len(tokens) == 0 or tokens[0][0] == "comment":
            continue
          
        # 0. closing indentation
        if len(tokens) == 1 and tokens[0][1] == '}':
            indent_level -= 1
              
        # 1. variable declaration / initialization
        elif (tokens[0][1] in cpp_datatypes and "(){" not in line):
            code = 4 * indent_level * " "
            
            variables[tokens[1][1]] = tokens[0][1]
            
            if "=" in line:
                # initialization
                for i in range(1, len(tokens)):
                    if tokens[i][1] != ";":
                        code += tokens[i][1] + " "
            else:
                #declaration
                pass
            
            if code:
                python_code.append(code)
        
        # 2. variables assigning
        elif (tokens[0][0] == "identifier" and "=" in line):
            code = 4 * indent_level * " "
            
            for token in tokens:
                if token[1] != ";":
                    code += token[1] + " "
                                
            # code = f"{tokens[0][1]} = {tokens[2][1]}"
            python_code.append(code)
            
        # 3. cout
        elif tokens[0][1] == "cout":
            code = (4 * indent_level * ' ') + "print("
            right_shift_count = 0
            
            for token in tokens:
                if token[1] == "cout":
                    continue
                
                if token[1] == "<<":
                    if right_shift_count > 0:
                        code += ", "
                    right_shift_count += 1
                    
                elif token[0] != "symbol":
                    if token[1] == "endl":
                        code = code[:-2]
                        continue
                    code += token[1]
            
            code += ")"
            python_code.append(code)
        
        # 4. while loop
        elif tokens[0][1] == "while":
            
            # while ka header precomputation
            code = 4 * indent_level * " "
            code += "while ("
            
            condition = []
            
            for i in range(2, len(tokens) - 2):
                condition.append(tokens[i][1])
        
            condition = ' '.join(condition)
            code += condition + "):"
            
            indent_level += 1
            
            python_code.append(code)
            
        # 5. increment / decrement operators
        elif "++" in line or "--" in line:
            code = 4 * indent_level * " "
            if "++" in line:
                for token in tokens:
                    if token[0] == "identifier":
                        code += f"{token[1]} += 1"
                        break
                    
            elif "--" in line:
                for token in tokens:
                    if token[0] == "identifier":
                        code += f"{token[1]} -= 1"
                        break
            
            python_code.append(code)
        
        # 6. cin
        elif tokens[0][1] == "cin":
            
            for i in range(2, len(tokens)):
                code = 4 * indent_level * " "
                print("inside loop: ", tokens[i])
                if tokens[i][0] == "identifier":
                    code += tokens[i][1] + " = "
                    
                    if variables[tokens[i][1]] == "int":
                        code += "int(input())"
                    elif variables[tokens[i][1]] == "string":
                        code += "input()"
                
                    python_code.append(code)
        
        # 7. function defintion
        elif tokens[0][1] in cpp_datatypes and "(){" in line:
            code = 4 * indent_level * " " + "def " + tokens[1][1] + "():"
            indent_level += 1
            
            functions.add(tokens[1][1])
            python_code.append(code)
        
        # 8. function calling
        elif tokens[0][0] == "identifier" and "()" in line and tokens[0][1] in functions:
            print("reaching")
            code = 4 * indent_level * " " + tokens[0][1] + "()"
            python_code.append(code)
        
        # testing
        print("tokens:",tokens)
        print("functions:", functions)

python_code.append("\nmain()")

# testing
print(python_code)

# testing
print("\nPython Code So Far:")
for line in python_code:
    print(line)
    
with open ("output.py", "w") as f:
    for line in python_code:
        f.write(line + "\n")
