import ast
import re

import numpy as np


def extract_functions(code, exclude_list=None):
    if not code:
        return []
    if exclude_list is None:
        exclude_list = []
    try:
        tree = ast.parse(code)
        lines = code.splitlines()
        functions = []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name in exclude_list:
                    continue
                start = node.lineno - 1
                end = node.end_lineno
                func_code = "\n".join(lines[start:end])
                doc_string = ast.get_docstring(node).strip()
                if not doc_string:
                    doc_string = f"A function named {node.name}."
                functions.append((func_code, doc_string))
    except Exception:
        functions = []
    return functions


def extract_subtasks(solution):
    try:
        subtasks = []
        blocks = re.findall(r"<subtask>(?s:.*?)</subtask>", solution)
        for subtask in blocks:
            description = re.findall(r"<description>(?s:.*?)</description>", subtask)[0].strip()
            subtasks.append((subtask, description))
        return subtasks
    except Exception:
        return []


def extract_function_name(function_code):
    return function_code.split("(")[0].split()[-1]


def extract_fenced_blocks(text, tag):
    """Concatenate the contents of all ```<tag> ... ``` blocks in `text`."""
    pattern = rf"```{tag}(?s:.*?)```"
    blob = ""
    for string in re.findall(pattern, text):
        blob += string.replace(f"```{tag}", "").replace("```", "") + "\n"
    return blob


def extract_first_fenced_block(text, tag):
    """Return the stripped contents of the first ```<tag> ... ``` block in `text`, or "" if none."""
    match = re.search(rf"```{tag}(?s:.*?)```", text)
    if match is None:
        return ""
    return match.group(0).replace(f"```{tag}", "").replace("```", "").strip()


def extract_if_condition(insight):
    return insight.split(", then ")[0].replace("If ", "").strip()


def extract_import_lines(data):
    import_lines = set()
    for item in data:
        code_prompt = item["code_prompt"]
        for line in code_prompt.split("\n"):
            if "import" in line:
                import_lines.add(line.strip())
    return "\n".join(list(import_lines))


def extract_max_iterations(log_file_path):
    try:
        with open(log_file_path, "r") as file:
            log_content = file.read()
        iteration_matches = re.findall(r"\[Iter (\d+)\]", log_content)
        iteration_numbers = [int(num) for num in iteration_matches]
        return max(iteration_numbers) if iteration_numbers else 0
    except FileNotFoundError:
        print(f"Error: File not found at path '{log_file_path}'")
        return 0
    except Exception as e:
        print(f"An error occurred: {e}")
        return 0


def libs_overlap_score(libs_1, libs_2):
    libs_1 = ast.literal_eval(libs_1)
    libs_2 = ast.literal_eval(libs_2)
    overlap = [1 if lib in libs_2 else 0 for lib in libs_1]
    return np.mean(overlap)
