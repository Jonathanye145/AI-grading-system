from src.download.canvas_downloader import download_submissions, rename_downloaded_files
from src.preprocessing.ast_comparison import main as preprocess_submissions
from src.database.models import extract_to_db
from src.grading.grader import main as grade_submissions
from src.grading.llm_feedback import generate_all_feedback
from src.submission.canvas_uploader import main as upload_grades

def run_pipeline():
    course_id, assignment_id, section_id = 123, 456, 789  # Update with actual values
    downloaded_files = download_submissions(course_id, assignment_id, section_id, False, "Assignment1")
    rename_downloaded_files(downloaded_files)
    preprocess_submissions()
    extract_to_db("./submissions")
    grade_submissions()
    generate_all_feedback()
    upload_grades()

if __name__ == "__main__":
    run_pipeline()