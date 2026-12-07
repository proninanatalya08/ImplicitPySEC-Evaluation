#Evaluation Metrics Module for ImplicitPySEC Contains standard classification metric functions (Recall, Precision, F1-Score, Accuracy)corresponding to RQ2 of the research paper.
#Computes standard SAST evaluation metrics based on confusion matrix counts.
    
#Formulas:
    # Recall    = TP / (TP + FN)
    # Precision = TP / (TP + FP)
    # F1-Score  = 2 * (Precision * Recall) / (Precision + Recall)
    # Accuracy  = (TP + TN) / (TP + FP + FN + TN)

def calculate_metrics(tp: int, fp: int, fn: int, tn: int) -> dict:
    
    # Avoid division by zero edge cases
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    
    f1 = (2 * (precision * recall)) / (precision + recall) if (precision + recall) > 0 else 0.0
    accuracy = (tp + tn) / (tp + fp + fn + tn) if (tp + fp + fn + tn) > 0 else 0.0
    
    return {
        "Recall": round(recall, 4),
        "Precision": round(precision, 4),
        "F1-Score": round(f1, 4),
        "Accuracy": round(accuracy, 4)
    }
