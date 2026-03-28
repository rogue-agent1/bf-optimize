#!/usr/bin/env python3
"""bf_optimize - Brainfuck optimizer & transpiler."""
import argparse, sys

def optimize(code):
    code = "".join(c for c in code if c in "+-<>.,[]")
    # Run-length encode +- and <>
    ops = []; i = 0
    while i < len(code):
        c = code[i]
        if c in "+-":
            count = 0
            while i < len(code) and code[i] in "+-":
                count += (1 if code[i] == "+" else -1); i += 1
            if count != 0: ops.append(("ADD", count))
        elif c in "<>":
            count = 0
            while i < len(code) and code[i] in "<>":
                count += (1 if code[i] == ">" else -1); i += 1
            if count != 0: ops.append(("MOVE", count))
        elif c == ".": ops.append(("OUT",)); i += 1
        elif c == ",": ops.append(("IN",)); i += 1
        elif c == "[":
            # Detect [-] pattern (clear cell)
            if i+2 < len(code) and code[i+1] == "-" and code[i+2] == "]":
                ops.append(("CLEAR",)); i += 3
            else: ops.append(("LOOP_START",)); i += 1
        elif c == "]": ops.append(("LOOP_END",)); i += 1
        else: i += 1
    return ops

def to_c(ops):
    lines = ["#include <stdio.h>", "int main() {", "  unsigned char tape[30000] = {0};", "  unsigned char *p = tape;"]
    indent = 1
    for op in ops:
        pad = "  " * indent
        if op[0] == "ADD": lines.append(f"{pad}*p += {op[1]};")
        elif op[0] == "MOVE": lines.append(f"{pad}p += {op[1]};")
        elif op[0] == "OUT": lines.append(f"{pad}putchar(*p);")
        elif op[0] == "IN": lines.append(f"{pad}*p = getchar();")
        elif op[0] == "CLEAR": lines.append(f"{pad}*p = 0;")
        elif op[0] == "LOOP_START": lines.append(f"{pad}while (*p) {{"); indent += 1
        elif op[0] == "LOOP_END": indent -= 1; lines.append(f"{'  '*indent}}}")
    lines.append("  return 0;"); lines.append("}")
    return "\n".join(lines)

def to_python(ops):
    lines = ["tape = [0]*30000", "ptr = 0"]
    indent = 0
    for op in ops:
        pad = "    " * indent
        if op[0] == "ADD": lines.append(f"{pad}tape[ptr] = (tape[ptr] + {op[1]}) % 256")
        elif op[0] == "MOVE": lines.append(f"{pad}ptr += {op[1]}")
        elif op[0] == "OUT": lines.append(f"{pad}print(chr(tape[ptr]), end='')")
        elif op[0] == "IN": lines.append(f"{pad}tape[ptr] = ord(input()[0]) if True else 0")
        elif op[0] == "CLEAR": lines.append(f"{pad}tape[ptr] = 0")
        elif op[0] == "LOOP_START": lines.append(f"{pad}while tape[ptr]:"); indent += 1
        elif op[0] == "LOOP_END": indent -= 1
    return "\n".join(lines)

def main():
    p = argparse.ArgumentParser(description="Brainfuck optimizer/transpiler")
    p.add_argument("file")
    p.add_argument("-t","--target",choices=["c","python","stats"],default="stats")
    a = p.parse_args()
    with open(a.file) as f: code = f.read()
    ops = optimize(code)
    if a.target == "stats":
        print(f"Original: {len(code)} chars")
        print(f"Optimized: {len(ops)} ops")
        from collections import Counter
        counts = Counter(op[0] for op in ops)
        for k, v in counts.most_common(): print(f"  {k}: {v}")
    elif a.target == "c": print(to_c(ops))
    elif a.target == "python": print(to_python(ops))

if __name__ == "__main__": main()
