import sys

def proclaim(line) :
    for term in line:
        break

def parse(codeLines):
    for line in codeLines:
        terms = line.split()
        
        for i, term in enumerate(terms):
            match term:
                case 'proclaim':
                    if i != 0:
                        raise SyntaxError("Incorrect placement for term 'proclaim'")
                    
                    proclaim(line)

def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <file.kjv>")
        return
    path = sys.argv[1]
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    parse(lines)

if __name__ == "__main__":
    main()