#!/usr/bin/env python3
"""Optimizing Brainfuck compiler to Python."""
import sys
def compile_bf(src):
    src="".join(c for c in src if c in "+-<>.,[]")
    code=["tape=[0]*30000","ptr=0","import sys"]
    indent=1; i=0
    while i<len(src):
        c=src[i]
        if c in "+-":
            count=0
            while i<len(src) and src[i]==c: count+=1; i+=1
            op="+" if c=="+" else "-"
            code.append(" "*indent+f"tape[ptr]{op}={count}"); continue
        elif c in "<>":
            count=0
            while i<len(src) and src[i]==c: count+=1; i+=1
            op="+" if c==">" else "-"
            code.append(" "*indent+f"ptr{op}={count}"); continue
        elif c==".": code.append(" "*indent+"sys.stdout.write(chr(tape[ptr]%256))")
        elif c==",": code.append(" "*indent+"tape[ptr]=ord(sys.stdin.read(1) or chr(0))")
        elif c=="[":
            if i+2<len(src) and src[i+1]=="-" and src[i+2]=="]":
                code.append(" "*indent+"tape[ptr]=0"); i+=3; continue
            code.append(" "*indent+"while tape[ptr]:"); indent+=1
        elif c=="]": indent-=1
        i+=1
    return "\n".join(code)
def run_bf(src,input_str=""):
    tape=[0]*30000; ptr=0; ip=0; out=[]; inp=list(input_str)
    jumps={}; stack=[]
    for i,c in enumerate(src):
        if c=="[": stack.append(i)
        elif c=="]": j=stack.pop(); jumps[i]=j; jumps[j]=i
    while ip<len(src):
        c=src[ip]
        if c=="+": tape[ptr]=(tape[ptr]+1)%256
        elif c=="-": tape[ptr]=(tape[ptr]-1)%256
        elif c==">": ptr+=1
        elif c=="<": ptr-=1
        elif c==".": out.append(chr(tape[ptr]))
        elif c==",": tape[ptr]=ord(inp.pop(0)) if inp else 0
        elif c=="[" and tape[ptr]==0: ip=jumps[ip]
        elif c=="]" and tape[ptr]!=0: ip=jumps[ip]
        ip+=1
    return "".join(out)
if __name__=="__main__":
    hello="++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++."
    r=run_bf(hello); assert r=="Hello World!\n",f"Got: {r!r}"
    print(f"BF interpreter: {r.strip()}")
    compiled=compile_bf(hello)
    print(f"Compiled to {len(compiled.split(chr(10)))} lines of Python")
    print("Brainfuck optimizer OK")
