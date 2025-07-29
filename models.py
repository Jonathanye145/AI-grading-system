import ast
import hashlib
from sqlalchemy import create_engine, Column, Integer, String, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import nbformat
import re

Base = declarative_base()

class Submission(Base):
    __tablename__ = 'submissions'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, nullable=False)
    sample_id = Column(Integer, nullable=True)
    sample_code = Column(Text, nullable=True)
    student_code = Column(Text, nullable=True)
    student_output = Column(Text, nullable=True)
    sample_output = Column(Text, nullable=True)
    comment = Column(Text, nullable=True)
    deduction = Column(Float, nullable=True)
    code_hash = Column(String, nullable=True)
    pattern_id = Column(Integer, nullable=True)

engine = create_engine('sqlite:///submissions.db')
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)

def extract_number(s):
    pattern = r"@(\d+)#"
    match = re.search(pattern, s)
    return int(match.group(1)) if match else None

def generate_ast_hash(code):
    try:
        code_ast = ast.dump(ast.parse(code), annotate_fields=False)
        return hashlib.md5(code_ast.encode()).hexdigest()
    except Exception as e:
        print(f"Error generating AST hash: {e}")
        return None

def assign_pattern_id(session):
    sample_ids = [result[0] for result in session.query(Submission.sample_id).distinct()]
    for sample_id in sample_ids:
        submissions = session.query(Submission).filter_by(sample_id=sample_id).all()
        unique_hashes = list(set([submission.code_hash for submission in submissions if submission.code_hash]))
        for pattern_id, unique_hash in enumerate(unique_hashes, start=1):
            for submission in submissions:
                if submission.code_hash == unique_hash:
                    submission.pattern_id = pattern_id
        try:
            session.commit()
        except Exception as commit_error:
            session.rollback()
            print(f"Error occurred while assigning pattern_id for sample_id {sample_id}: {commit_error}")

def extract_to_db(submission_dir):
    session = Session()
    try:
        for submission_file in os.listdir(submission_dir):
            if "graded" not in submission_file:
                if "fullmark" in submission_file:
                    student_id = extract_number(submission_file)
                    if submission_file.endswith('.ipynb') and student_id:
                        try:
                            student_notebook_path = os.path.join(submission_dir, submission_file)
                            with open(student_notebook_path, 'r', encoding='utf-8') as f:
                                student_notebook = nbformat.read(f, as_version=4)
                            submission = Submission(
                                student_id=student_id,
                                sample_id=None,
                                sample_code=None,
                                student_code=None,
                                student_output=None,
                                sample_output=None,
                                comment=None,
                                deduction=0.0
                            )
                            session.add(submission)
                            try:
                                session.commit()
                            except Exception as commit_error:
                                session.rollback()
                                print(f"Error occurred while committing data for {submission_file}: {commit_error}")
                        except Exception as e:
                            print(f"An error occurred while processing {submission_file}: {e}")
                    continue
                student_id = extract_number(submission_file)
                if submission_file.endswith('.ipynb') and student_id:
                    try:
                        student_notebook_path = os.path.join(submission_dir, submission_file)
                        with open(student_notebook_path, 'r', encoding='utf-8') as f:
                            student_notebook = nbformat.read(f, as_version=4)
                        wrong_code_cells = [cell for cell in student_notebook.cells if cell.cell_type == 'code' and "# Output did not match sample answer." in cell.source]
                        for cell in wrong_code_cells:
                            sample_cell = student_notebook.cells[student_notebook.cells.index(cell) + 2]
                            sample_code = sample_cell.source
                            sample_ranking = sample_cell.metadata.get('order', None)
                            if sample_ranking is None:
                                print(f"No order metadata found for cell in {submission_file}")
                            sample_output = ''.join([out.get('text', '') for out in sample_cell.outputs]) if sample_cell.outputs else "No output"
                            student_code = cell.source
                            student_code_hash = generate_ast_hash(student_code)
                            student_output = ''.join([out.get('text', '') for out in cell.outputs]) if cell.outputs else "No output"
                            submission = Submission(
                                student_id=student_id,
                                sample_id=sample_ranking,
                                sample_code=sample_code,
                                student_code=student_code,
                                student_output=student_output,
                                sample_output=sample_output,
                                deduction=0.0,
                                code_hash=student_code_hash,
                                pattern_id=None
                            )
                            session.add(submission)
                        try:
                            session.commit()
                        except Exception as commit_error:
                            session.rollback()
                            print(f"Error occurred while committing data for {submission_file}: {commit_error}")
                    except Exception as e:
                        print(f"An error occurred while processing {submission_file}: {e}")
        assign_pattern_id(session)
    finally:
        session.close()