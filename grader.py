import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
import os
import re
import asyncio
from asyncio import WindowsSelectorEventLoopPolicy
from src.database.models import Submission, Session, generate_ast_hash, extract_number

asyncio.set_event_loop_policy(WindowsSelectorEventLoopPolicy())

def remove_cells(notebook):
    print_pattern = re.compile(r"^\s*print\(.+\)\s*$")
    pip_install_pattern = re.compile(r"^\s*pip\s+install")
    notebook.cells = [cell for cell in notebook.cells if not print_pattern.match(cell.source) and not pip_install_pattern.match(cell.source) and cell.source.strip() != '']
    return notebook

def combine_solution_notebooks(directory='.'):
    notebook_files = [f for f in os.listdir(directory) if f.endswith('.ipynb') and 'solution' in f]
    notebook_files.sort(key=lambda x: int(re.findall(r'\d+', x)[-1]) if re.findall(r'\d+', x) else 0)
    combined_notebook = nbformat.v4.new_notebook()
    for notebook_file in notebook_files:
        notebook = read_notebook(notebook_file)
        combined_notebook.cells.extend(notebook.cells)
    with open('sample_answer.ipynb', 'w', encoding='utf-8') as f:
        nbformat.write(combined_notebook, f)

def execute_notebook(notebook_path, kernel_name="python3"):
    with open(notebook_path, "r", encoding="utf-8") as f:
        notebook = nbformat.read(f, as_version=4)
    ep = ExecutePreprocessor(timeout=600, kernel_name=kernel_name)
    ep.preprocess(notebook, {"metadata": {"path": "./"}})
    with open(notebook_path, "w", encoding="utf-8") as f:
        nbformat.write(notebook, f)
    return notebook

def read_notebook(notebook_path):
    with open(notebook_path, 'r', encoding='utf-8') as f:
        return nbformat.read(f, as_version=4)

def grade_cells(sample_cells, student_cells, notebook, submission_file):
    marks = 0
    total = 0
    insert_positions = []
    sample_code = [cell for cell in sample_cells if cell.cell_type == 'code']
    student_code = [cell for cell in student_cells if cell.cell_type == 'code']
    session = Session()
    
    if len(sample_code) > len(student_code):
        total += len(sample_code) - len(student_code)
    elif len(student_code) > len(sample_code):
        total += len(student_code) - len(sample_code)
    
    student_id = extract_number(submission_file)
    for index, (sample_cell, student_cell) in enumerate(zip(sample_code, student_code)):
        if sample_cell.cell_type == 'code' and student_cell.cell_type == 'code':
            total += 1
            sample_output = ''.join([out.get('text', '') for out in sample_cell.outputs]) if sample_cell.outputs else "No output"
            student_output = ''.join([out.get('text', '') for out in student_cell.outputs]) if student_cell.outputs else "No output"
            sample_id = sample_cell.metadata.get('order', index + 1)
            
            if 'input(' in student_cell.source:
                if sample_cell.source == student_cell.source:
                    marks += 1
                else:
                    student_cell.source += "\n# Code did not match sample answer."
                    insert_positions.append((student_cell, sample_cell))
                    store_submission(session, student_id, sample_id, sample_cell.source, student_cell.source, sample_output, student_output)
            else:
                if sample_output == student_output:
                    marks += 1
                else:
                    student_cell.source += "\n# Output did not match sample answer."
                    insert_positions.append((student_cell, sample_cell))
                    store_submission(session, student_id, sample_id, sample_cell.source, student_cell.source, sample_output, student_output)
    
    for cells in reversed(insert_positions):
        student_cell, sample_cell = cells
        position = notebook.cells.index(student_cell) + 1
        warning_cell = nbformat.v4.new_markdown_cell()
        warning_cell.source = "<div style=\"background-color:red;color:white;\">Output or Code did not match sample answer.</div>"
        notebook.cells.insert(position, warning_cell)
        notebook.cells.insert(position + 1, nbformat.v4.new_code_cell(source=sample_cell.source, outputs=sample_cell.outputs, metadata=sample_cell.metadata))
        end_cell = nbformat.v4.new_markdown_cell()
        end_cell.source = "<div style=\"background-color:red;color:white;\">End of sample code.</div>"
        notebook.cells.insert(position + 2, end_cell)
    
    session.close()
    return marks, total

def store_submission(session, student_id, sample_id, sample_code, student_code, sample_output, student_output):
    existing_submission = session.query(Submission).filter_by(student_id=student_id, sample_id=sample_id).first()
    if existing_submission:
        return
    submission = Submission(
        student_id=student_id,
        sample_id=sample_id,
        sample_code=sample_code,
        student_code=student_code,
        sample_output=sample_output,
        student_output=student_output,
        comment=None,
        deduction=1.0,
        code_hash=generate_ast_hash(student_code)
    )
    session.add(submission)
    session.commit()

def add_report(notebook, marks, total):
    report_cell = nbformat.v4.new_markdown_cell()
    report_cell.source = f"## Grading Report\n- Marks: {marks}\n- Total: {total}"
    notebook.cells.append(report_cell)

def marking_meta(x):
    i = 1
    for cell in x.cells:
        if cell.cell_type == 'code':
            cell.metadata['order'] = i
            i += 1
    with open('sample_answer.ipynb', 'w', encoding='utf-8') as f:
        nbformat.write(x, f)

def count_cells(x):
    return sum(1 for cell in x.cells if cell.cell_type == 'code')

def main():
    confirmation = input("Are the component files in order? Press Enter to continue or Ctrl+C to cancel: ")
    if confirmation:
        print("Terminating the script as instructed.")
        return
    print("Current directory:", os.getcwd())
    print("Starting...")
    confirmation = input("Do you want combine notebook? (y/n): ")
    if confirmation.lower() == 'y':
        combine_solution_notebooks()
    
    sample_notebook = read_notebook('sample_answer.ipynb')
    marking_meta(sample_notebook)
    submission_dir = 'submissions'
    print(f"Files in submissions directory: {os.listdir(submission_dir)}")
    
    for submission_file in os.listdir(submission_dir):
        if submission_file.endswith('.ipynb'):
            print(f"Grading notebook: {submission_file}")
            try:
                student_notebook_path = os.path.join(submission_dir, submission_file)
                student_notebook = read_notebook(student_notebook_path)
                student_notebook = remove_cells(student_notebook)
                match = count_cells(student_notebook) == count_cells(sample_notebook)
                marks, total = grade_cells(sample_notebook.cells, student_notebook.cells, student_notebook, submission_file)
                add_report(student_notebook, marks, total)
                if marks == total:
                    graded_student_notebook_path = os.path.join(submission_dir, f'FullMark_{submission_file}')
                elif not match:
                    graded_student_notebook_path = os.path.join(submission_dir, f'unmatch_{submission_file}')
                elif marks == 0:
                    graded_student_notebook_path = os.path.join(submission_dir, f'zero_{submission_file}')
                else:
                    graded_student_notebook_path = os.path.join(submission_dir, f'graded_{submission_file}')
                with open(graded_student_notebook_path, 'w', encoding='utf-8') as f:
                    nbformat.write(student_notebook, f)
            except Exception as e:
                print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()