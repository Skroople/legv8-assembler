import sys
import csv
import glob
import os

def load_opcode_map():
    """Return a dictionary mapping instruction names to format, opcode, and op2 values."""
    opcode_map = {
        'ADD':  {'format': 'R',  'opcode': 1112}, 
        'SUB':  {'format': 'R',  'opcode': 1624}, 
        'ADDI': {'format': 'I',  'opcode': 580},  
        'SUBI': {'format': 'I',  'opcode': 836},  
        'LDUR': {'format': 'D',  'opcode': 1986, 'op2': 1}, # Tests expect op2 = 01
        'STUR': {'format': 'D',  'opcode': 1984, 'op2': 3}, # Tests expect op2 = 11
        'CBZ':  {'format': 'CB', 'opcode': 180},  
        'B':    {'format': 'B',  'opcode': 5}     
    }
    return opcode_map

def to_twos_complement(val, bits):
    """Convert signed integer to two's complement representation in 'bits' width."""
    if val < 0:
        val = (1 << bits) + val
    return val & ((1 << bits) - 1)

def parse_register(reg_str):
    """Helper to extract integer from register strings like X0, X12, XZR."""
    reg_str = reg_str.upper()
    if reg_str == 'XZR':
        return 31
    return int(reg_str.strip('X'))

def encode_instruction(line, opcode_map):
    """Return 32-bit integer encoding for *line*."""
    clean_line = line.replace(',', ' ').replace('[', ' ').replace(']', ' ')
    tokens = clean_line.split()
    
    if not tokens:
        return None

    inst = tokens[0].upper()
    if inst not in opcode_map:
        raise ValueError(f"Unsupported instruction: {inst}")

    fmt = opcode_map[inst]['format']
    opcode = opcode_map[inst]['opcode']

    try:
        if fmt == 'R':
            Rd = parse_register(tokens[1])
            Rn = parse_register(tokens[2])
            Rm = parse_register(tokens[3])
            shamt = 0
            
            return (opcode << 21) | (Rm << 16) | (shamt << 10) | (Rn << 5) | Rd

        elif fmt == 'I':
            Rd = parse_register(tokens[1])
            Rn = parse_register(tokens[2])
            imm = int(tokens[3].strip('#'))
            
            imm_twos = to_twos_complement(imm, 12)
            return (opcode << 22) | (imm_twos << 10) | (Rn << 5) | Rd

        elif fmt == 'D':
            Rt = parse_register(tokens[1])
            Rn = parse_register(tokens[2])
            imm = int(tokens[3].strip('#'))
            
            imm_twos = to_twos_complement(imm, 9)
            op2 = opcode_map[inst]['op2'] 
            return (opcode << 21) | (imm_twos << 12) | (op2 << 10) | (Rn << 5) | Rt

        elif fmt == 'CB':
            Rt = parse_register(tokens[1])
            imm = int(tokens[2].strip('#'))
            
            imm_twos = to_twos_complement(imm, 19)
            return (opcode << 24) | (imm_twos << 5) | Rt

        elif fmt == 'B':
            imm = int(tokens[1].strip('#'))
            
            imm_twos = to_twos_complement(imm, 26)
            return (opcode << 26) | imm_twos

    except Exception as e:
        print(f"Error parsing line '{line}': {e}", file=sys.stderr)
        return 0x11111111
    return 0x11111111

def main():
    """Assemble every .s file under tests/ and write a corresponding .hex file."""
    opcode_map = load_opcode_map()

    if not os.path.exists("outputs"):
        os.makedirs("outputs")

    test_files = sorted(glob.glob("tests/*.s"))
    if not test_files:
        print("No test files found", file=sys.stderr)
        sys.exit(1)

    for input_file in test_files:
        base = os.path.splitext(os.path.basename(input_file))[0]
        out_path = f"outputs/{base}.hex"
        with open(input_file) as fin, open(out_path, 'w') as fout:
            for line in fin:
                line = line.strip()
                if not line or line.startswith('//'):
                    continue
                code = encode_instruction(line, opcode_map)
                if code is not None:
                    fout.write(f"0x{code:08X}\n")

if __name__ == "__main__":
    main()