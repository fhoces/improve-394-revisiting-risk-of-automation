# Improvement of "Revisiting the risk of automation" (Arntz, Gregory and Zierahn)

Economics Letters 159, 2017, pp. 157-160.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code that goes from a public survey
file and a printed list of automation probabilities to the share of US workers at high risk of automation. The choices fixed in advance give 11.9 percent
by job and 41.8 percent by occupation, against 9 and 38 in the article. Two choices changed after that result was known give 8.97 and 37.96 percent. On 25
December 2026 the project lead ruled that this form counts ("Yes, 394 to 6", on the scale of 1 to 7 then in use), so the study is at level 4 of 6 after improvement. The article is behind a paywall, so the method was taken from an earlier version of it, a working paper, and from the open preview.
Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The article**: https://doi.org/10.1016/j.econlet.2017.07.001 (paywall).
- **The earlier version**: OECD Social, Employment and Migration Working Paper 189, https://doi.org/10.1787/5jlz9h56dvq7-en. Save it as `oecd_wp189.pdf`.
- **The authors' results by occupation**: https://www.zew.de/fileadmin/FTP/div/Results_EL_occupations.xlsx.
- **The survey file** (OECD Survey of Adult Skills, US public-use file of 2012): https://webfs.oecd.org/piaac/cy1-puf-data/CSV/prgusap1_2012.csv.
- **Frey and Osborne (2013)**: https://www.oxfordmartin.ox.ac.uk/downloads/academic/The_Future_of_Employment.pdf. Save it as `frey_osborne_2013.pdf`.
- **The match of occupation codes**: https://www.bls.gov/soc/isco_soc_crosswalk.xls (US Bureau of Labor Statistics; it has to be downloaded in a browser), saved
  as `isco_soc_crosswalk.xlsx`; and, for one variant, the file of the Institute for Structural Research named in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with numpy, pandas, scipy, openpyxl and PyMuPDF. From `improved/`, with the files in `inputs/`:

    python3 -I code/run_all.py inputs out          # the choices fixed in advance, ten seconds
    python3 -I code/diagnostics.py inputs out      # 16 forms of the model, two to ten minutes
    python3 -I code/after_the_miss.py inputs out   # the form found after the result, a few seconds
