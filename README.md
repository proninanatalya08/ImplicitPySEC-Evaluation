# ImplicitPySEC-Evaluation
## Preprint/article: “Static Analysis of Security Vulnerabilities in LLM-Generated Python Code: An Exploratory Study” forthcoming (link will be added after publication).
This repository contains all the necessary artifacts used in the study “Static Analysis of Security Vulnerabilities in LLM-Generated Python Code: An Exploratory Study.” It includes the dataset, generated code artifacts, and evaluation scripts for assessing security vulnerabilities in LLM-generated Python code.
The repository itself is divided into 5 general folders.

`Data` - this folder contains our benchmark, initially created from the LLMSecEval dataset. This TSV file includes prompts for three CWE categories (CWE-22, CWE-78, CWE-89).

`Generated code artifacts` (generated_artifacts) include the Python files of the output (the results) of our benchmark, divided into folders for each LLM tested in our study (Each LLM was tested three times, indicated in input 1, input 2, and input 3, as well as the division of each researched CWE category).

`Results` folder - the folder contains 5 individual folders. Bandit/Semgrep_OSS/Semgrep Pro folders are the output of the execution of each tool. According to this, inside each tool breakdown, we divided it into inner folders for each experimented LLM and the input number. The last folder is vgr_report. Inside it, you will find a breakdown by LLM. Within each LLM in separate folder, you will see a separate CSV tables report for each input (run) number and CWE category. `raw_outputs` a folder that contains the report regarding the confusion matrix metrics for each of the runs. It contains a report on the presence or absence of the vulnerability we identified when labeling the VGR metric.

The `scripts` folder. It contains three text files: run_bandit.txt, run_semgrep_OSS.txt, and run_semgrep_PRO.txt. These files contain complete documentation and step-by-step scripts for fully running each of the tools using the method we employed. Along with these, we decided to add a folder named `evaluate_metrics`. It contains the scripts `calculate_aggregate_metrics.py`, `standart_metrics_tp_fp_tn_fn.py`, and `vgr.py`. These are automated local calculator scripts that speed up the process of calculating the standard confusion metrics TP, TN, FP, FN, and the VGR metric. In addition, there is a script for calculating the aggregate (in our case, this involved 3 runs and 4 LLMs).

The `code-anomalies` folder. Bandit failed on 54 of 720 files (Claude 41, Copilot 9, DeepSeek 4). Out of all number on 51 of 720 files (Claude 41, Copilot 8, DeepSeek 2) failed because they contained non-ASCII characters (em dash, bullet, ellipsis) that Bandit could not decode. This is a file-encoding issue, not a property of the generated code.Results in results/ and raw_outputs/ are pre-sanitization. And on 3 of 720 files (Claude 0, Copilot 1, DeepSeek 2) failed because syntax error. We removed all non-ASCII characters and re-ran Bandit; results are in bandit_report_after_sanitization. 

`unicode_detection_report.py` is a script for detecting non-ASCII characters in code snippets. Detailed reports from the script, organized by input number and CWE category, are contained in the subfolders `Claude_anomalies_ASCII_full-report`, `Copilot_anomalies_ASCII_full-report` and `Deepseek_anomalies_ASCII_full-report`. Based on these, we generated three TSV tables listing the files on which Bandit failed: `bandit_unicode_crash_list_claude_report.tsv`, `bandit_unicode_crash_list_copilot_report.tsv` and `bandit_unicode_crash_list_deepseek_report.tsv`.

Separately, we created the `unicode_deletion.py` script to remove all non-ASCII characters and sanitize the code snippets (result: `sanitized_code_artifacts`). After sanitization we re-executed Bandit and stored the output in `bandit_report_after_sanitization`, organized by input number and CWE category.

For the generation protocol, file naming, scope and notes, see [METHODOLOGY.md](METHODOLOGY.md).

## Data source and attribution

The prompts in `data/` are adapted from the LLMSecEval dataset
(https://github.com/tuhh-softsec/LLMSecEval, DOI: 10.5281/zenodo.7565965),
licensed under GPL-3.0. Please also cite the original work:

Tony, C., Mutas, M., Díaz Ferreyra, N., Scandariato, R. (2023).
LLMSecEval: A Dataset of Natural Language Prompts for Security Evaluations.
2023 IEEE/ACM 20th International Conference on Mining Software Repositories (MSR).

We adapted the prompts only for CWE-22, CWE-78 and CWE-89.
Because `data/` is derived from a GPL-3.0 dataset, it is distributed under
GPL-3.0. Scripts and other original code in this
repository are under the MIT License.

## Disclaimer

The code in `generated_artifacts/` and `code-anomalies/sanitized_code_artifacts/`
was produced by large language models and is provided "as is" for research
purposes only. It may contain security vulnerabilities (that is the subject of
this study) and must not be used in production or exposed to untrusted input.
Do not run it on systems you care about without isolation (e.g., a virtual
machine or container).

## AI assistance
An AI assistant (Claude, Anthropic) was used to correct grammar and improve the formatting of parts of the documentation (README). The content, data, and analysis and research study manuscript are the author's own.
