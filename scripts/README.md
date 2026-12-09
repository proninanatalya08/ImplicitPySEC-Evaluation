The Scripts folder provides a step-by-step overview and guidance on how to run all evaluated SAST tools in our study and calculate the metrics.

run_bandit and run_semgrep (OSS/PRO) are text step by step roadmap files, but please make sure we run Bandit in CMD and Semgrep (OSS/PRO) in the Colab environment. Additionally, please follow the instructions indicated in each of the file, because all of the steps divided and indicated after comments sections, with following instructions.

An additional subfolder evaluate_metrics was added to establish an automated Python-based script calculator regarding the formulas that we used in our study.
## evaluate_metrics

These scripts are manual calculators. They do not read tool outputs (Bandit/Semgrep JSON) or VGR reports. You enter already-counted values: TP, FP, FN, TN come from comparing each tool's findings with the manual labels in results/vgr_report/, and the per-run counts are listed in results/raw_outputs/.

- vgr.py - asks for the number of vulnerable artifacts and the total number of artifacts, prints VGR = vulnerable / total * 100%.
- standart_metrics_tp_fp_tn_fn.py - function calculate_metrics(tp, fp, fn, tn) returning Recall, Precision, F1-Score and Accuracy for one run. If a denominator is 0 (for example, TP + FP = 0), the metric is returned as 0.0.
- calculate_aggregate_metrics.py - micro-averaged metrics across the 4 LLMs for one CWE category and one tool. It asks for 4 values each of TP, FP, FN and TN: one value per LLM, where each value is already the sum of that LLM's 3 runs. The script sums the four values and prints Precision, Recall, F1, Accuracy and Balanced Accuracy. If a denominator is 0, the metric is printed as N/A instead of 0.0.
Note: the two metric scripts treat division by zero differently (0.0 vs N/A).
