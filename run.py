import sys

class KJVInterpreter:
    def __init__(self):
        self.env = {}
        self.functions = {}

    def parse(self, lines):
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if line.startswith('ministry '):
                func_name = line.split()[1].split('(')[0]
                arg = line[line.find('(')+1:line.find(')')]
                block = []
                i += 1
                while i < len(lines) and lines[i].strip() != 'amen':
                    if lines[i].strip() != 'let it be written':
                        block.append(lines[i])  # keep indentation
                    i += 1
                self.functions[func_name] = (arg, block)
            elif line.startswith('declareth '):
                parts = line[len('declareth '):].split('=', 1)
                var = parts[0].strip()
                val = parts[1].strip().strip('"')
                self.env[var] = val
            elif line.startswith('ifso '):
                cond = line[len('ifso '):].split(' is ')
                var = cond[0].strip()
                val = cond[1].strip().strip('"')
                i += 1
                block = []
                while i < len(lines) and lines[i].strip() not in ['otherwise', 'amen']:
                    if lines[i].strip() != 'let it be written':
                        block.append(lines[i])  # keep indentation
                    i += 1
                if self.env.get(var) == val:
                    self.execute_block(block)
                if i < len(lines) and lines[i].strip() == 'otherwise':
                    i += 1
                    else_block = []
                    while i < len(lines) and lines[i].strip() != 'amen':
                        else_block.append(lines[i])
                        i += 1
                    if self.env.get(var) != val:
                        self.execute_block(else_block)
            # Function call detection anywhere in the line
            elif '(' in line and ')' in line:
                func_name = line.split('(')[0].strip()
                if func_name in self.functions:
                    arg_val = line[line.find('(')+1:line.find(')')]
                    self.call_function(func_name, arg_val)
            i += 1

    def execute_block(self, block):
        for line in block:
            stripped = line.lstrip()
            # Debug: print the line being processed
            # print(f"DEBUG: Processing line: {stripped}")
            if stripped.startswith('proclaim '):
                msg = stripped[len('proclaim '):].strip()
                if '+' in msg:
                    parts = [p.strip() for p in msg.split('+')]
                    out = ''
                    # Special case: "string" + a + b
                    if len(parts) == 3 and parts[0].startswith('"') and parts[0].endswith('"'):
                        s = parts[0][1:-1]
                        v1 = self.env.get(parts[1], parts[1])
                        v2 = self.env.get(parts[2], parts[2])
                        def is_number(val):
                            try:
                                float(val)
                                return True
                            except:
                                return False
                        if is_number(v1) and is_number(v2):
                            sum_val = str(float(v1) + float(v2))
                            print(f"{s}{sum_val}")
                        else:
                            print(f"{s}{v1}{v2}")
                    else:
                        i = 0
                        while i < len(parts):
                            p = parts[i]
                            if i+1 < len(parts):
                                v1 = self.env.get(parts[i], parts[i])
                                v2 = self.env.get(parts[i+1], parts[i+1])
                                try:
                                    out += str(float(v1) + float(v2))
                                    i += 2
                                    continue
                                except:
                                    pass
                            p = p.strip()
                            if p.startswith('"') and p.endswith('"'):
                                out += p[1:-1]
                            elif p in self.env:
                                out += self.env[p]
                            else:
                                out += self.env.get(p, p)
                            i += 1
                        print(out)
                else:
                    if msg.startswith('"') and msg.endswith('"'):
                        print(msg[1:-1])
                    elif msg in self.env:
                        print(self.env[msg])
                    else:
                        print(msg)
            elif stripped.startswith('heareth '):
                var = stripped[len('heareth '):].strip()
                while True:
                    val = input()
                    try:
                        float(val)
                        self.env[var] = val
                        break
                    except ValueError:
                        print(f"Error: Please enter a valid number for '{var}'.")
            elif '(' in stripped and ')' in stripped:
                func_name = stripped.split('(')[0].strip()
                if func_name in self.functions:
                    arg_val = stripped[stripped.find('(')+1:stripped.find(')')]
                    self.call_function(func_name, arg_val)

    def call_function(self, func_name, arg_val):
        arg, block = self.functions[func_name]
        # If arg_val is a variable, use its value
        val = arg_val.strip('"')
        if val in self.env:
            val = self.env[val]
        old_val = self.env.get(arg)
        self.env[arg] = val
        self.execute_block(block)
        if old_val is not None:
            self.env[arg] = old_val
        else:
            del self.env[arg]

def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <file.kjv>")
        return
    path = sys.argv[1]
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    interpreter = KJVInterpreter()
    interpreter.parse(lines)

if __name__ == "__main__":
    main()