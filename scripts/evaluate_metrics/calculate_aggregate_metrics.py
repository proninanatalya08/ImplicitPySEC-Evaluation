# Aggregate Evaluation Metrics Script for ImplicitPySEC
# Computes global metrics (Precision, Recall, F1, Accuracy, Balanced Accuracy)
# across multiple experimental runs by summing confusion matrix values.


# 1. Data Entry
print("--- Enter True Positives (TP) ---")
tp1 = int(input("Enter TP for input number 1: "))
tp2 = int(input("Enter TP for input number 2: "))
tp3 = int(input("Enter TP for input number 3: "))
tp4 = int(input("Enter TP for input number 4: "))
tp_sum = tp1 + tp2 + tp3 + tp4

print("\n--- Enter False Positives (FP) ---")
fp1 = int(input("Enter FP for input number 1: "))
fp2 = int(input("Enter FP for input number 2: "))
fp3 = int(input("Enter FP for input number 3: "))
fp4 = int(input("Enter FP for input number 4: "))
fp_sum = fp1 + fp2 + fp3 + fp4

print("\n--- Enter False Negatives (FN) ---")
fn1 = int(input("Enter FN for input number 1: "))
fn2 = int(input("Enter FN for input number 2: "))
fn3 = int(input("Enter FN for input number 3: "))
fn4 = int(input("Enter FN for input number 4: "))
fn_sum = fn1 + fn2 + fn3 + fn4

print("\n--- Enter True Negatives (TN) ---")
tn1 = int(input("Enter TN for input number 1: "))
tn2 = int(input("Enter TN for input number 2: "))
tn3 = int(input("Enter TN for input number 3: "))
tn4 = int(input("Enter TN for input number 4: "))
tn_sum = tn1 + tn2 + tn3 + tn4

#Function for safe division (0/0 protection)
def safe_div(numerator, denominator):
    return numerator / denominator if denominator != 0 else None

# 2. Calculating Global Metrics
recall = safe_div(tp_sum, tp_sum + fn_sum)
precision = safe_div(tp_sum, tp_sum + fp_sum)

if precision is not None and recall is not None and (precision + recall) > 0:
    f1 = 2 * (precision * recall) / (precision + recall)
else:
    f1 = None

accuracy = safe_div(tp_sum + tn_sum, tp_sum + fp_sum + fn_sum + tn_sum)

# Calculating Specificity
specificity = safe_div(tn_sum, tn_sum + fp_sum)

# Calculating Balanced Accuracy
if recall is not None and specificity is not None:
    balanced_accuracy = (recall + specificity) / 2
else:
    balanced_accuracy = None

# 3. Output of results with processing: None -> N/A
print("\n=== Results ===")
print("TP SUM=",tp_sum, "FP SUM=",fp_sum, "FN SUM=",fn_sum, "TN SUM=",tn_sum)

print(f"Precision: {f'{precision * 100:.2f}%' if precision is not None else 'N/A'}")
print(f"Recall: {f'{recall * 100:.2f}%' if recall is not None else 'N/A'}")
print(f"F1: {f'{f1 * 100:.2f}%' if f1 is not None else 'N/A'}")
print(f"Accuracy: {f'{accuracy * 100:.2f}%' if accuracy is not None else 'N/A'}")
print(f"Balanced Accuracy: {f'{balanced_accuracy * 100:.2f}%' if balanced_accuracy is not None else 'N/A'}")

