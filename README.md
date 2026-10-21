# legv8-assembler

A Python assembler for a subset of **LEGv8** (the ARMv8-based teaching ISA from Patterson & Hennessy). It turns assembly source into 32-bit machine code, one hex word per instruction.

Built for a Computer Organization course. The handout is in [PROJECT_EXPLANATION.md](PROJECT_EXPLANATION.md) and [ASSIGNMENT.md](ASSIGNMENT.md).

## Supported instructions

| Format | Instructions | Fields |
|---|---|---|
| R | `ADD`, `SUB` | opcode(11) Rm(5) shamt(6) Rn(5) Rd(5) |
| I | `ADDI`, `SUBI` | opcode(10) imm(12) Rn(5) Rd(5) |
| D | `LDUR`, `STUR` | opcode(11) address(9) op2(2) Rn(5) Rt(5) |
| CB | `CBZ` | opcode(8) offset(19) Rt(5) |
| B | `B` | opcode(6) offset(26) |

## How it works

1. **Tokenize** each line: strip comments and punctuation, read the mnemonic and operands (`X1`, `#12`, `[X2, #8]`).
2. **Look up** the format and opcode for the mnemonic in an opcode map.
3. **Pack the fields** with shifts and ORs into a 32-bit word, e.g. for R-format: `opcode << 21 | Rm << 16 | shamt << 10 | Rn << 5 | Rd`.
4. **Signed fields** (immediates and branch offsets) are converted to two's complement at their field width (9, 12, 19 or 26 bits) by masking, so negative values encode correctly.

## Run

```bash
python assembler_skeleton.py   # assembles tests/*.s into outputs/*.hex
python auto_grade.py           # compares outputs/ with answers/
```

All six test programs match the expected machine code (100/100).
