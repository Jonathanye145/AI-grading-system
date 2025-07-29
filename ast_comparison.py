import os
import ast
import nbformat
import numpy as np

def extract_important_nodes(tree):
    important_nodes = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Assign, ast.Expr)):
            important_nodes.append(node)
    return important_nodes

def compare_asts(ast1, ast2):
    nodes1 = extract_important_nodes(ast1)
    nodes2 = extract_important_nodes(ast2)
    matched_nodes = 0
    for node1 in nodes1:
        for node2 in nodes2:
            if type(node1) == type(node2):
                matched_nodes += 1
                break
    total_nodes = max(len(nodes1), len(nodes2))
    similarity_score = matched_nodes / total_nodes if total_nodes > 0 else 0
    return similarity_score

def load_notebook(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        return nbformat.read(f, as_version=4)

def save_notebook(notebook, file_path):
    with open(file_path, 'w', encoding='utf-8') as f:
        nbformat.write(notebook, f)

def is_pip_install_only(cell_source):
    lines = [line.strip() for line in cell_source.strip().splitlines()]
    return lines[0].lower().startswith('pip install') and len(lines) == 1

def is_single_print(cell_source):
    try:
        tree = ast.parse(cell_source)
        return len(tree.body) == 1 and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Call) \
               and isinstance(tree.body[0].value.func, ast.Name) and tree.body[0].value.func.id == 'print'
    except SyntaxError:
        return False

def main():
    sample_notebook_path = 'sample_answer.ipynb'
    submissions_dir = 'submissions'
    report = []
    
    sample_notebook = load_notebook(sample_notebook_path)
    sample_cells = [cell for cell in sample_notebook['cells'] if cell['cell_type'] == 'code' and cell['source'].strip()]
    
    for student_file in os.listdir(submissions_dir):
        if not student_file.endswith('.ipynb'):
            continue
        
        student_file_path = os.path.join(submissions_dir, student_file)
        student_notebook = load_notebook(student_file_path)
        
        student_cells = [
            cell for cell in student_notebook['cells']
            if cell['cell_type'] == 'code' and cell['source'].strip()
            and not is_pip_install_only(cell['source'])
            and not is_single_print(cell['source'])
        ]
        scores_matrix = np.zeros((len(sample_cells), len(student_cells)))
        for i, sample_cell in enumerate(sample_cells):
            for j, student_cell in enumerate(student_cells):
                try:
                    if 'pip install' in student_cell['source']:
                        continue
                    sample_ast = ast.parse(sample_cell['source'])
                    student_ast = ast.parse(student_cell['source'])
                    scores_matrix[i, j] = compare_asts(sample_ast, student_ast)
                except Exception as e:
                    report.append(f"Error parsing AST in {student_file}, cell {i + 1}: {str(e)}")
        
        matched_indices = []
        for i in range(min(len(sample_cells), len(student_cells))):
            row, col = np.unravel_index(np.argmax(scores_matrix, axis=None), scores_matrix.shape)
            if scores_matrix[row, col] < 0.7:
                break
            matched_indices.append((row, col))
            scores_matrix[row, :] = 0
            scores_matrix[:, col] = 0
        
        reversed_order = False
        for i in range(len(matched_indices) - 1):
            if matched_indices[i][1] > matched_indices[i + 1][1]:
                reversed_order = True
                break
        
        missing_cells = set(range(len(sample_cells))) - {row for row, col in matched_indices}
        extra_cells = set(range(len(student_cells))) - {col for row, col in matched_indices}
        
        report.append(f"{student_file}: Reversed Order: {reversed_order}")
        report.append(f"{student_file}: Missing Cells: {missing_cells}")
        report.append(f"{student_file}: Extra Cells: {extra_cells}")
        
        if missing_cells or extra_cells or reversed_order:
            modified_file_path = student_file_path.replace('.ipynb', f'_Modified{"_Reversed" if reversed_order else ""}.ipynb')
            for missing_index in sorted(missing_cells):
                student_notebook['cells'].insert(missing_index, nbformat.v4.new_code_cell('# cell missing'))
            save_notebook(student_notebook, modified_file_path)
            
    for item in report:
        print(item)

if __name__ == "__main__":
    main()