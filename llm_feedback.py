from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
from src.database.models import Submission, Session
import ast
import difflib

def analyze_code_differences(sample_code, student_code):
    try:
        sample_ast = ast.dump(ast.parse(sample_code), indent=2)
        student_ast = ast.dump(ast.parse(student_code), indent=2)
        diff = difflib.unified_diff(sample_ast.splitlines(), student_ast.splitlines(), lineterm='')
        return '\n'.join(diff)
    except SyntaxError:
        return "Syntax error in student code, unable to parse AST."

def generate_feedback(sample_id, pattern_id, session):
    # Get a representative submission for the (sample_id, pattern_id) pair
    submission = session.query(Submission).filter_by(sample_id=sample_id, pattern_id=pattern_id).first()
    if not submission:
        return None
    
    sample_code = submission.sample_code or ""
    student_code = submission.student_code or ""
    sample_output = submission.sample_output or "No output"
    student_output = submission.student_output or "No output"
    
    model_name = "meta-llama/Llama-3-8b"  # Update with actual model path
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name)
    
    # Detailed prompt with chain-of-thought reasoning
    prompt = f"""
    You are an expert programming instructor tasked with grading a student's code submission. Your goal is to provide concise, constructive feedback explaining why the student's code is incorrect and suggest specific improvements. Follow these steps:

    1. Compare the sample code and student code to identify key differences (e.g., syntax errors, logical mistakes).
    2. Analyze the sample output and student output to determine if the error affects the result.
    3. Provide a clear explanation of the error, focusing on the root cause.
    4. Suggest a specific fix or improvement, referencing the sample code where relevant.
    5. Avoid repeating feedback for similar errors; this feedback applies to a group of similar submissions.

    Sample Code:
    ```python
    {sample_code}
    ```

    Student Code:
    ```python
    {student_code}
    ```

    Sample Output:
    ```
    {sample_output}
    ```

    Student Output:
    ```
    {student_output}
    ```

    Code Differences (AST-based):
    ```
    {analyze_code_differences(sample_code, student_code)}
    ```

    Feedback:
    """
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_length=1000, num_return_sequences=1, temperature=0.7)
    feedback = tokenizer.decode(outputs[0], skip_special_tokens=True).split("Feedback:")[-1].strip()
    
    # Update all submissions with the same sample_id and pattern_id
    submissions = session.query(Submission).filter_by(sample_id=sample_id, pattern_id=pattern_id).all()
    for sub in submissions:
        sub.comment = feedback
    session.commit()
    
    return feedback

def generate_all_feedback():
    session = Session()
    try:
        # Get all unique (sample_id, pattern_id) pairs
        unique_pairs = session.query(Submission.sample_id, Submission.pattern_id).distinct().all()
        for sample_id, pattern_id in unique_pairs:
            if sample_id is None or pattern_id is None:
                continue
            print(f"Generating feedback for sample_id: {sample_id}, pattern_id: {pattern_id}")
            feedback = generate_feedback(sample_id, pattern_id, session)
            if feedback:
                print(f"Feedback generated: {feedback}")
    finally:
        session.close()