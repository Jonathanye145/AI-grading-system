import re
import requests
import os
import json
import time
from src.database.models import Submission, Session

API_URL = "https://umd.instructure.com/api/v1/"
API_TOKEN = "1133~Gon9XBsDjORS5dglXcGhGWb01NDmPWxookIuayTt6NfFsuNvIiwN2NUmFXW9Zm1T"

HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}

def bulk_grade_assignment(course_id, assignment_id, student_grades):
    endpoint = f"{API_URL}courses/{course_id}/assignments/{assignment_id}/submissions/update_grades"
    print(student_grades)
    try:
        response = requests.post(endpoint, headers=HEADERS, data=student_grades)
        if response.status_code != 200:
            print(f"Failed to bulk grade assignment. Error: {response.text}")
        else:
            response_data = response.json()
            if "errors" in response_data:
                print(f"Failed to bulk grade assignment. Errors: {response_data['errors']}")
            elif response.status_code == 200:
                print("Successfully bulk graded assignment for students.")
            else:
                print(f"Failed to bulk grade assignment. Error: {response.text}")
    except requests.RequestException as e:
        print(f"Error while making request: {e}")

def main():
    session = Session()
    total_mark = int(input("Enter the total mark: "))
    student_grades_and_comments = {}
    
    try:
        for submission in session.query(Submission).all():
            student_id = submission.student_id
            if student_id not in student_grades_and_comments:
                student_grades_and_comments[student_id] = {"deductions": 0, "comments": [], "processed_samples": set()}
            if submission.sample_id in student_grades_and_comments[student_id]["processed_samples"]:
                continue
            student_grades_and_comments[student_id]["processed_samples"].add(submission.sample_id)
            student_grades_and_comments[student_id]["deductions"] += submission.deduction
            if submission.comment and submission.comment.strip():
                comment_with_title = f"For code #{submission.sample_id}:\n{submission.comment}"
                student_grades_and_comments[student_id]["comments"].append(comment_with_title)
        
        grade_data = {}
        for student_id, info in student_grades_and_comments.items():
            final_grade = total_mark - info["deductions"]
            concatenated_comments = "\n\n".join(info["comments"])
            grade_data[f"grade_data[{student_id}][posted_grade]"] = final_grade
            grade_data[f"grade_data[{student_id}][text_comment]"] = concatenated_comments
        
        with open('data.txt', 'r') as file:
            data = json.load(file)
        
        print(f'Grades and comments to be posted for {data["assignments"]}:')
        confirmation = input("Do you want to post these grades and comments? (y/n): ")
        if confirmation.lower() != 'y':
            print("Cancelled the grade posting.")
            return
        bulk_grade_assignment(data["course_id"], data["assignment_id"], grade_data)
        
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    main()