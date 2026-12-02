# plik służący do generacji pliku mfcc_tables.h potrzebnego w robot_glosowy_SR/firmware

import numpy as np
import cmsisdsp as dsp
import cmsisdsp.mfcc as mfcc
from cmsisdsp.datatype import F32

# Parametry 1:1 z ../cnn/data_handler.py
SAMPLE_RATE = 16000
FFT_LEN = 512
NB_MEL_FILTERS = 40
NB_DCT_OUTPUTS = 13
FMIN = 20.0
FMAX = 4000.0

# 1. Okno Hanninga
window = dsp.arm_hanning_f32(FFT_LEN)

# 2. Bank filtrów Mel (HTK, norm=None)
filt_len, filt_pos, packed_filters = mfcc.melFilterMatrix(
    F32, FMIN, FMAX, NB_MEL_FILTERS, SAMPLE_RATE, FFT_LEN
)

# 3. Macierz DCT-II (ortho)
dct_matrix = mfcc.dctMatrix(F32, NB_DCT_OUTPUTS, NB_MEL_FILTERS)


def format_array(name, data, c_type, per_line=8):
    lines = [f"const {c_type} {name}[{len(data)}] = {{"]
    for i in range(0, len(data), per_line):
        chunk = data[i : i + per_line]
        if c_type == "float32_t":
            vals = ", ".join(f"{x:.8e}f" for x in chunk)
        else:
            vals = ", ".join(f"{int(x)}U" for x in chunk)
        lines.append(f"    {vals},")
    lines.append("};\n")
    return "\n".join(lines)


header = [
    "#ifndef MFCC_TABLES_H",
    "#define MFCC_TABLES_H",
    "",
    '#include "arm_math.h"',
    "",
    f"#define MFCC_FFT_LEN        {FFT_LEN}",
    f"#define MFCC_HOP_LEN        320",
    f"#define MFCC_NB_MEL_FILTERS {NB_MEL_FILTERS}",
    f"#define MFCC_NB_DCT_OUTPUTS {NB_DCT_OUTPUTS}",
    f"#define MFCC_NUM_FRAMES     49",
    "",
    format_array("mfcc_window_coefs", window, "float32_t"),
    format_array("mfcc_dct_coefs", dct_matrix, "float32_t"),
    format_array("mfcc_filter_pos", filt_pos, "uint32_t"),
    format_array("mfcc_filter_lengths", filt_len, "uint32_t"),
    format_array("mfcc_filter_coefs", packed_filters, "float32_t"),
    "#endif // MFCC_TABLES_H",
]

with open("mfcc_tables.h", "w") as f:
    f.write("\n".join(header))

print(f"Wygenerowano mfcc_tables.h (packed_filters: {len(packed_filters)} floatów)")