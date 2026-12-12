import argparse
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

MEMORY_SIZE = 1 << 21
REGISTER_COUNT = 128

@dataclass
class Instruction:
    op: int
    b: int = 0
    c: int = 0
    d: int = 0
    e: int = 0
    line: int = 0

def number(s):
    try: return int(s.strip(), 0)
    except ValueError as exc: raise ValueError(f"Некорректное число: {s}") from exc

def check(v, bits, field, line):
    if v < 0 or v >= (1 << bits):
        raise ValueError(f"Строка {line}: поле {field} не помещается в {bits} бит")

def assemble(path):
    code=[]
    with open(path, encoding="utf-8-sig") as f:
        for n, raw in enumerate(f, 1):
            line=raw.split("#",1)[0].strip()
            if not line: continue
            p=[x.strip() for x in line.split(",")]
            op=p[0].upper(); a=p[1:]
            try:
                if op=="LOAD" and len(a)==2:
                    b,c=map(number,a); check(b,7,"B",n); check(c,20,"C",n)
                    ins=Instruction(2,b,c,line=n)
                elif op=="READ" and len(a)==2:
                    b,c=map(number,a); check(b,7,"B",n); check(c,7,"C",n)
                    ins=Instruction(1,b,c,line=n)
                elif op=="WRITE" and len(a)==2:
                    b,c=map(number,a); check(b,7,"B",n); check(c,21,"C",n)
                    ins=Instruction(3,b,c,line=n)
                elif op=="AND" and len(a)==4:
                    b,c,d,e=map(number,a)
                    for v,bits,name in [(b,12,"B"),(c,7,"C"),(d,7,"D"),(e,7,"E")]: check(v,bits,name,n)
                    ins=Instruction(5,b,c,d,e,n)
                else: raise ValueError("неизвестная команда или неверное число аргументов")
            except ValueError as exc:
                raise ValueError(f"Строка {n}: {exc}") from exc
            code.append(ins)
    return code

def encode(x):
    w=x.op
    if x.op in (1,2,3): w |= x.b<<3 | x.c<<10
    elif x.op==5: w |= x.b<<3 | x.c<<15 | x.d<<22 | x.e<<29
    else: raise ValueError(f"Неизвестная операция: {x.op}")
    return w

def decode(w):
    op=w&7
    if op in (1,2,3):
        mask=0xFFFFF if op==2 else 0x1FFFFF
        return Instruction(op,(w>>3)&0x7f,(w>>10)&mask)
    if op==5:
        return Instruction(5,(w>>3)&0xfff,(w>>15)&0x7f,(w>>22)&0x7f,(w>>29)&0x7f)
    raise ValueError(f"Неизвестный код операции: {op}")

def write_binary(code,path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    with open(path,"wb") as f:
        for x in code: f.write(encode(x).to_bytes(5,"little"))

def read_binary(path):
    data=Path(path).read_bytes()
    if len(data)%5: raise ValueError("Размер бинарного файла не кратен 5 байтам")
    return [int.from_bytes(data[i:i+5],"little") for i in range(0,len(data),5)]

def print_bytes(code):
    for x in code:
        print(", ".join(f"0x{b:02X}" for b in encode(x).to_bytes(5,"little")))

def run_vm(binary,dump,start,end):
    if start<0 or end<start or end>=MEMORY_SIZE: raise ValueError("Неверный диапазон дампа")
    program=read_binary(binary)
    regs=[0]*REGISTER_COUNT
    memory=[0]*MEMORY_SIZE
    for pc,w in enumerate(program):
        x=decode(w)
        if x.op==2: regs[x.b]=x.c
        elif x.op==1:
            address=regs[x.b]
            if address>=MEMORY_SIZE: raise ValueError(f"Команда {pc}: адрес чтения вне памяти")
            regs[x.c]=memory[address]
        elif x.op==3: memory[x.c]=regs[x.b]
        elif x.op==5:
            address=regs[x.d]+x.b
            if address>=MEMORY_SIZE: raise ValueError(f"Команда {pc}: адрес AND вне памяти")
            regs[x.e]=regs[x.c]&memory[address]
    root=ET.Element("memory")
    for addr in range(start,end+1):
        ET.SubElement(root,"cell",address=str(addr),value=str(memory[addr]))
    tree=ET.ElementTree(root); ET.indent(tree,space="  ")
    Path(dump).parent.mkdir(parents=True,exist_ok=True)
    tree.write(dump,encoding="utf-8",xml_declaration=True)
    print(f"Выполнено команд: {len(program)}")
    print(f"Дамп памяти сохранён: {dump}")

def self_test():
    tests=[
        (Instruction(2,121,504),"CA E3 07 00 00"),
        (Instruction(1,88,102),"C1 9A 01 00 00"),
        (Instruction(3,125,141),"EB 37 02 00 00"),
        (Instruction(5,713,68,94,22),"4D 16 A2 D7 02")]
    for x,expected in tests:
        got=" ".join(f"{b:02X}" for b in encode(x).to_bytes(5,"little"))
        assert got==expected, f"{got} != {expected}"
    print("Все 4 теста кодирования пройдены.")

def main():
    parser=argparse.ArgumentParser(description="Ассемблер и интерпретатор УВМ — вариант 7")
    sub=parser.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("asm"); a.add_argument("source"); a.add_argument("output"); a.add_argument("--test",action="store_true")
    r=sub.add_parser("run"); r.add_argument("binary"); r.add_argument("dump"); r.add_argument("start",type=number); r.add_argument("end",type=number)
    sub.add_parser("self-test")
    args=parser.parse_args()
    try:
        if args.cmd=="self-test": self_test()
        elif args.cmd=="asm":
            code=assemble(args.source); write_binary(code,args.output)
            print(f"Ассемблировано команд: {len(code)}")
            if args.test: print_bytes(code)
        else: run_vm(args.binary,args.dump,args.start,args.end)
    except (OSError,ValueError,AssertionError) as e:
        print(f"Ошибка: {e}",file=sys.stderr); return 1
    return 0

if __name__=="__main__": raise SystemExit(main())
