rngdetect (version 0.1.0, main index, CPU, --jobs 1) screens of columns of sheet "Fig. S9":

  python -m rngdetect.cli screen s9_columns_input.csv --jobs 1 --out <dir>      -> s9_columns_screen.json
    Columns of fig_s9.csv, whole or in part: B_all, H_all, E_rows94on, K_rows94on, T_first93,
    AB_first93, E_all, K_all, T_all, AB_all (778 sequences incl. sub-sequences).
    Hits: K_all (numpy_legacy:uniform, seed 42, stream 0-92, 3.605 + 2u) and E_all (same stream,
    rows 2-93, 1.836 + u). No hit in B, H, rows 94 onward of E and K, or any part of T and AB.

  python -m rngdetect.cli screen s9_first93_input.csv --jobs 1 --out <dir>      -> s9_first93_screen.json
    First 93 rows of E, T, AB and K. Same two hits; none in T or AB.

Not run to completion: a screen of 120-row windows of every column of every sheet other than S8
(the 600 s per-file limit was reached with no hits); it is not used as evidence.
