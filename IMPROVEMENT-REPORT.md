# Improvement report: job-level and occupation-level automation risk in the United States

| | |
|---|---|
| Study | Revisiting the risk of automation |
| Authors | Melanie Arntz, Terry Gregory and Ulrich Zierahn, 2017 |
| Version used | Economics Letters 159, 157-160, https://doi.org/10.1016/j.econlet.2017.07.001 . The article is behind a paywall: only the abstract and the open preview were read, with the authors' results workbook. The method is taken from the same authors' OECD working paper 189 (2016, an earlier version) and IZA Discussion Paper 12428 (2019) |
| Census score before | 3 of 6: code not published |
| Census score after | 5 of 6: code written by the census project runs from public files and the printed probabilities, and a form of the model found after a first miss gives both main numbers; marks "our code", "form chosen after the miss". Filed at 4 on 25 December 2026; the project lead ruled the same day that the form counts ("Yes, 394 to 6", on the scale of 1 to 7 then in use) |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6 (search, code, checks, report, and a second check by a separate agent), under the census project's improvement protocol |
| Cost | 5.31 dollars at API list prices: 3.39 for the searches, the code and its checks and 1.92 for the second check and this repository |

## 1. Summary
The authors published results by occupation, but no code and no inputs. This repository adds code that goes from the public survey file and the printed Frey-Osborne probabilities to both main numbers. It gives 11.9 percent of workers at high risk at the job level (the study: 9) and 41.8 percent at the occupation level (the study: 38). The drop from one to the other returns, but neither number is matched by the choices that were fixed in advance. A second check then looked for the reason in the authors' printed coefficients and occupation table. With two choices changed the program gives 8.97 and 37.96 percent, and nearly all the other printed results. That form was found after the miss. The project lead ruled that it counts ("Yes, 394 to 6", 25 December 2026, on the scale of 1 to 7 then in use), so the study is at level 5 of 6 after improvement. The miss of the frozen choices stays on record below. The article is behind a paywall, so the method was taken from an earlier version of it, a working paper, and from the open preview.

## 2. What the authors published
- The institute's page for the article offers one workbook: the automation potential of 37 two-digit occupations and the share of jobs at high risk in each. It holds no code, inputs or employment counts.
- Searched on 18 November 2026: the publisher's page (refused the script), GitHub, Zenodo, Harvard Dataverse, OSF, Crossref and the web. No code was found.
- Searched on 25 December 2026: the institute's page again (the same workbook), OpenAlex (no open copy), GitHub (nothing), and two pages that may hold a copy of the article, at ResearchGate and at LISER (both refused the script).

## 3. What was improved
- `code/run_all.py` builds the sample and variables from the US public-use file of the OECD Survey of Adult Skills (PIAAC, 2012). It gives each worker every Frey-Osborne probability of his or her two-digit occupation, and fits the authors' model in rounds that weigh those probabilities.
- The same program puts every worker at the median job of the occupation and predicts again. This gives the occupation-level number.
- `code/diagnostics.py` was written after the miss. It compares 16 forms of the model with the printed coefficients.
- `code/after_the_miss.py` was written by the second check, also after the miss. It finds the form that gives the printed coefficients and the potentials by occupation.

## 4. How it was checked
The choices were written down before a model was run, with one exception. That the link of the model (logit or probit) is open was noted only after the first run. The table is about the frozen run.

| Check | Ours | Study | Result |
|---|---|---|---|
| Workers at high risk, job level | 11.91 percent | 9 percent | failed |
| Workers at high risk, occupation level | 41.84 percent | 38 percent | failed |
| Means of the variables, OECD paper, Table 2 | 41 of 42 within .001 | | all but numeracy |
| Sample: workers by occupation | 2041 | whole numbers of workers in every occupation of the workbook | agrees (31 occupations with a printed share, 21 of them above zero) |
| Coefficients, OECD paper, Table 3 | all 42 significant ones have the same sign, correlation .994 | | 13 of 53 within one printed standard error |
| Potential by occupation, workbook | 37 occupations | | mean gap .046, largest .188 |
| High-risk workers in the occupations with a printed share | 235 | 175 | missed |

- With the survey's weights the two numbers are 12.3 and 43.2 percent.
- Two tests had to miss, and did. Shuffled probabilities give 0 percent. The mean probability of the occupation, with no model, gives 27 percent.
- The outputs were the same from a clean copy. A missing input stops the run.
- **Two editions of one input.** The match between occupation codes is the table of the US Bureau of Labor Statistics. Its site refuses scripts, so the copy that another public replication package holds was used. The same
  table from another publisher, the Institute for Structural Research, has 12 pairs of codes that differ. With it the job-level number is 12.10 percent, and the occupation-level number does not change.
- **Diagnostic, after the miss.** Our coefficients are about 1.6 times the printed ones, which is the usual ratio of a logit to a probit. Of the 16 forms, a probit with the other choices unchanged is closest to Table 3 (mean gap .11, against .60 for the logit). It gives 11.4 and 41.1 percent, still a miss. None of the 16 forms gives 9 percent. The job-level number runs from 11.3 to 25.0 percent. The open preview of the article speaks of a "fractional response model", which fits both a logit and a probit.
- **Second check, frozen choices.** A separate agent wrote its own version from the frozen choices, with another estimation routine. It gives the same 11.91 and 41.84 percent. So the miss does not come from a slip in the program.
- **Second check, after the miss.** Two choices explain the miss. The judge of the first was Table 3 alone, among 8 forms. The judge of the second was the potential of the 37 occupations in the workbook alone, among 8 forms. The 9 and the 38 percent were not used to choose. The two judges are not independent of them, however: the workbook's potentials alone give 38.0 percent.

| | Frozen run | Two choices changed after the miss | Study |
|---|---|---|---|
| Link, and the prediction that enters the weights | logit, predicted probability | probit, linear index | not stated |
| Workers behind the median job | the 2041 of the model | all 3507 employed, each variable where it is answered | not stated |
| Job level | 11.91 percent | 8.97 percent | 9 percent |
| Occupation level | 41.84 percent | 37.96 percent | 38 percent |
| Mean and median potential, OECD paper, Table 4 | 42.2 and 40.1 percent | 37.8 and 34.8 percent | 38 and 35 percent |
| Coefficients within one printed standard error | 13 of 53 | 53 of 53 | |
| Potentials by occupation, mean gap | .046 | .0015 (35 of 37 within .005) | |
| High-risk workers in the occupations with a printed share | 235 | 175, the same count in 29 of 31 occupations | 175 |

  With shuffled probabilities the same form puts 5 of 53 coefficients within one standard error and gives 0 percent. The 16 forms are in `out/after_weights.tsv` and `out/after_medians.tsv`. The second check tried about nine more that are not in these files: each occupation code once, the crosswalk of the other publisher, no survey weight, weighted medians, and only the tasks at the median.

## 5. What it does not do
- The frozen choices do not reproduce the 9 or the 38 percent. The form that does was chosen after the miss was known. It counts for the level by the project lead's ruling, with the mark "form chosen after the miss".
- It does not show an error of the authors. The article was not read, and it may state the two choices that we first made differently.
- It does not cover the other countries of the OECD paper, and it does not judge the Frey-Osborne probabilities.

## 6. Choices the paper does not state
`out/choices.tsv` lists all of them. Those that matter most:
- The link of the model. The frozen run uses a logit. The OECD paper names none.
- The prediction that enters the weights. The OECD paper compares the printed probabilities with a predicted value and does not say on which scale. The frozen run uses the predicted probability. The printed coefficients return with the linear index of a probit.
- The unit of the probability when the lines of a worker are weighed. We use fractions. With percent the job-level number is 22 to 25 percent.
- The median job. We put every variable at its median, over the workers of the model. Over all employed workers the potentials of the workbook return. With means in place of medians the occupation-level number falls to 3 percent.
- The sample. The authors' workbook settles it. Using that workbook also means that the choice of plain shares was made with the 38 percent in view.

## 7. How to get the data
The repository holds no data. `inputs/SOURCES.tsv` gives each address and checksum.
- PIAAC 2012, US public-use file: OECD, direct download.
- Frey and Osborne (2013), appendix table: Oxford Martin School, direct download.
- Crosswalk from ISCO-08 to SOC 2010: US Bureau of Labor Statistics, https://www.bls.gov/soc/isco_soc_crosswalk.xls (the site refuses scripts, a person can download it).
- The same crosswalk from the Institute for Structural Research (IBS), direct download. It is used for the sensitivity run only.
- OECD working paper 189: OECD iLibrary. It is used for the checks only.
- Results workbook of the authors: ZEW, direct download. It is used for the checks only.

## 8. How to run it
Python 3.11 with numpy 1.26, pandas 2.2, openpyxl 3.1, PyMuPDF 1.27 and scipy 1.13. From the folder `improved/`, with the files in `inputs/`:

    python3 -I code/run_all.py inputs out
    python3 -I code/diagnostics.py inputs out
    python3 -I code/after_the_miss.py inputs out

The first takes about ten seconds, the second two to ten minutes, the third a few seconds.

## 9. Files
There is no folder with files of the authors.

- `code/`: the three programs.
- `out/`: checks, runs, choices and tables. The tables hold our numbers and whether they agree, not the authors' printed values.
- `log/frozen.txt`: the choices written before the first run, with dated additions.
- `test/`: the run from a clean copy.
