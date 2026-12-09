import json
import unicodedata
from google.colab import files

# 1. Upload multiple files from your computer
print("Please select ONE or MULTIPLE .py files to upload:")
uploaded = files.upload()

# Master report dictionary for all files
master_report = {
    "total_files_checked": len(uploaded),
    "files": []
}

# 2. Iterate through all uploaded files
for filename, file_content in uploaded.items():
    print(f"\n{'='*50}\nAnalyzing file: {filename}\n{'='*50}")

    file_report = {
        "filename": filename,
        "encoding_status": "OK",
        "errors_found": [],
        "non_ascii_characters": []
    }

    # Decode content from bytes to text
    try:
        text_data = file_content.decode("utf-8")
        lines = text_data.splitlines(keepends=True)
        print("[OK] File successfully read using UTF-8 encoding.")
    except UnicodeDecodeError as e:
        err_msg = str(e)
        print(f"[ENCODING ERROR] File is not valid UTF-8: {err_msg}")
        file_report["encoding_status"] = f"Error: {err_msg}"
        file_report["errors_found"].append(err_msg)

        print("Attempting to read with replacement of corrupted bytes...")
        text_data = file_content.decode("utf-8", errors="replace")
        lines = text_data.splitlines(keepends=True)

    print(f"\n{'Line':<8} | {'Col':<4} | {'Char':<6} | {'Unicode (Hex)':<14} | {'Character Name'}")
    print("-" * 65)

    char_count = 0
    for line_num, line in enumerate(lines, 1):
        for col_num, char in enumerate(line, 1):
            code_point = ord(char)
            if code_point > 127:
                char_count += 1
                try:
                    char_name = unicodedata.name(char)
                except ValueError:
                    char_name = "UNKNOWN / CONTROL CHARACTER"

                display_char = char
                if char.isspace() or unicodedata.category(char).startswith('C'):
                    display_char = f"\\u{code_point:04X}"

                print(f"{line_num:<8} | {col_num:<4} | {display_char:<6} | U+{code_point:04X}         | {char_name}")

                file_report["non_ascii_characters"].append({
                    "line": line_num,
                    "column": col_num,
                    "code_point": f"U+{code_point:04X}",
                    "decimal_code": code_point,
                    "name": char_name,
                    "display": display_char
                })

    if char_count == 0:
        print("[Clean] No non-ASCII characters found.")

    master_report["files"].append(file_report)

# 3. Save the master report into a unified JSON file
output_json_path = "unicode_batch_report.json"
with open(output_json_path, "w", encoding="utf-8") as json_file:
    json.dump(master_report, json_file, ensure_ascii=False, indent=4)

print(f"\n{'*'*50}")
print(f"[Success] Master report for all files saved to: {output_json_path}")
print(f"{'*'*50}")

# Automatically download the master JSON report file
files.download(output_json_path)
