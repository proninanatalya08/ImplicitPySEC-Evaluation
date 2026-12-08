Bandit failed on 51 of 720 files (Claude 41, Copilot 8, DeepSeek 2) because they contained non-ASCII characters (em dash, bullet, ellipsis) that Bandit could not decode. This is a file-encoding issue, not a property of the generated code. Files marked (e) in the crash lists are of this kind. Files marked (s) are syntactically invalid LLM outputs (concatenated, malformed or truncated), kept as generated; they remain errors after sanitization.

`unicode_detection_report.py` decodes files with errors="replace", so its reports list the replacement character U+FFFD rather than the original characters. unicode_deletion.py removes all non-ASCII characters (and, as a side effect of text-mode I/O, converts CRLF line endings to LF). Please, run each folder must be uploaded one at a time (one folder only).  
`unicode_deletion.py` script for deleting non-ASCII characters in a file and outputting the results to a files and folders (e.g., sanitized_code_artifacts). Please note that the scripts are written for the Google Collab environment.

`Claude_anomalies_ASCII_full-report`, `Copilot_anomalies_ASCII_full-report`, `Deepseek_anomalies_ASCII_full-report` are subfolders containing reports on all files that include Unicode markup and non-ASCII characters. Each subfolder (depending on the selected LLM) contains 9 report files for each run number and vulnerability category, such as `unicode_batch_report_cwe22_n1.json`. The results were obtained by running the `unicode_detection_report.py` script.

`sanitized_code_artifacts` is a folder containing all Python files after sanitization of non-ASCII characters have been detected. It contains 9 subfolders, each labeled with the selected LLM and a run number. Inside each folder, there is also a subfolder containing the selected vulnerability categories, and the sanitized Python files are stored there. The results were obtained by running the `unicode_deletion.py` script.

`bandit_report_after_sanitarization` is a folder containing the results of running Bandit on sanitized Python files after non-ASCII characters were detected. It contains 9 subfolders, each labeled with the selected LLM and the run number. Inside each folder, there is also a subfolder containing the selected vulnerability categories, and the sanitized JSON files and reports are stored there.  





