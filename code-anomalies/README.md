`code-anomalies` - This is a folder containing all the artifacts that triggered a false positives or errors during the initial check. In our case, it's just Bandit. At the moment, the folder is divided into 5 subfolders, as well as 3 TSV tables containing reports, as well as two Python files.

`bandit_unicode_crash_list_claude_report.tsv`, `bandit_unicode_crash_list_copilot_report.tsv`, `bandit_unicode_crash_list_deepseek_report.tsv` are reports on all files that failed to launch and for which Bandit returned an error. Each report contains tables organized by vulnerability class and run number. Please note that (e) - means exception during scanning the file; and (s) - means syntax error.

`unicode_detection_report.py` script for detecting non-ASCII characters in a file and outputting the results to a tables (e.g., Claude_anomalies_ASCII_full-report, Copilot_anomalies_ASCII_full-report, Deepseek_anomalies_ASCII_full-report). Please, run each folder must be uploaded one at a time (one folder only).  
`unicode_deletion.py` script for deleting non-ASCII characters in a file and outputting the results to a files and folders (e.g., sanitized_code_artifacts). Please note that the scripts are written for the Google Collab environment.

`Claude_anomalies_ASCII_full-report`, `Copilot_anomalies_ASCII_full-report`, `Deepseek_anomalies_ASCII_full-report` are subfolders containing reports on all files that include Unicode markup and non-ASCII characters. Each subfolder (depending on the selected LLM) contains 9 report files for each run number and vulnerability category, such as `unicode_batch_report_cwe22_n1.json`. The results were obtained by running the `unicode_detection_report.py` script.

`sanitized_code_artifacts` is a folder containing all Python files after sanitization of non-ASCII characters have been detected. It contains 9 subfolders, each labeled with the selected LLM and a run number. Inside each folder, there is also a subfolder containing the selected vulnerability categories, and the sanitized Python files are stored there. The results were obtained by running the `unicode_deletion.py` script.

`bandit_report_after_sanitarization` is a folder containing the results of running Bandit on sanitized Python files after non-ASCII characters were detected. It contains 9 subfolders, each labeled with the selected LLM and the run number. Inside each folder, there is also a subfolder containing the selected vulnerability categories, and the sanitized JSON files and reports are stored there.  





