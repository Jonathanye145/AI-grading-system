import requests
import os
import re
import json
import time
import shutil

API_URL = "https://umd.instructure.com/api/v1/"
API_TOKEN = "1133~Gon9XBsDjORS5dglXcGhGWb01NDmPWxookIuayTt6NfFsuNvIiwN2NUmFXW9Zm1T"

HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}

def rate_limit_check(response):
    remaining = int(response.headers.get('X-RateLimit-Remaining', -1))
    reset_time = int(response.headers.get('X-RateLimit-Reset', -1))
    if remaining == 0:
        sleep_time = reset_time - int(time.time())
        if sleep_time > 0:
            print(f"Rate limit reached. Sleeping for {sleep_time} seconds.")
            time.sleep(sleep_time)

def get_courses():
    response = requests.get(f"{API_URL}courses", headers=HEADERS)
    rate_limit_check(response)
    return json.loads(response.text)

def get_assignments(course_id):
    response = requests.get(f"{API_URL}courses/{course_id}/assignments?per_page=200", headers=HEADERS)
    rate_limit_check(response)
    return json.loads(response.text)

def get_sections(course_id):
    response = requests.get(f"{API_URL}courses/{course_id}/sections", headers=HEADERS)
    rate_limit_check(response)
    return json.loads(response.text)

def get_students_in_section(course_id, section_id):
    students_in_section = {}
    url = f"{API_URL}sections/{section_id}/enrollments?per_page=200"
    while url:
        response = requests.get(url, headers=HEADERS)
        rate_limit_check(response)
        enrollments = json.loads(response.text)
        students_in_section.update({enrollment['user']['id']: enrollment['user']['name'] for enrollment in enrollments})
        links = response.links
        url = links['next']['url'] if 'next' in links else None
    return students_in_section

def extract_number_from_folder(folder):
    match = re.search(r'(\d+)$', folder)
    return int(match.group(1)) if match else 0

def download_submissions(course_id, assignment_id, section_id, download_next, assignment_name):
    students_in_section = get_students_in_section(course_id, section_id)
    print("Students in Section:", students_in_section)
    downloaded_files = []
    latest_submissions = {}
    url = f"{API_URL}courses/{course_id}/assignments/{assignment_id}/submissions?per_page=200&include[]=user"
    
    folders = [d for d in os.listdir('.') if os.path.isdir(d) and 'submissions' in d]
    if os.path.exists('submissions'):
        if download_next:
            highest_postfix = max([extract_number_from_folder(folder) for folder in folders])
            os.rename('submissions', f'submissions_{assignment_name}_{highest_postfix + 1}')
        else:
            shutil.rmtree('submissions')
    os.makedirs('submissions')
    
    while url:
        response = requests.get(url, headers=HEADERS)
        rate_limit_check(response)
        submissions = json.loads(response.text)
        for submission in submissions:
            student_id = submission['user_id']
            if student_id not in students_in_section:
                print(f"Skipping submission from {student_id}")
                continue
            submitted_at = submission.get('submitted_at', None)
            if student_id not in latest_submissions or (submitted_at and submitted_at > latest_submissions[student_id].get('submitted_at', '')):
                latest_submissions[student_id] = submission
        links = response.links
        url = links['next']['url'] if 'next' in links else None
    
    print("Latest Submissions:", latest_submissions.keys())
    
    for student_id, submission in latest_submissions.items():
        student_name = submission['user'].get('name', 'Unknown')
        attachments = submission.get('attachments', [])
        for attachment in attachments:
            file_url = attachment['url']
            file_name = attachment['filename']
            response = requests.get(file_url, allow_redirects=True, headers=HEADERS)
            renamed_file = f"{student_name}@{student_id}#{file_name}"
            with open(os.path.join('submissions', renamed_file), 'wb') as f:
                f.write(response.content)
            downloaded_files.append(renamed_file)
    return downloaded_files

def rename_downloaded_files(downloaded_files):
    downloaded_files.sort(key=lambda s: (s.split('@')[0].split()[-1], s.split('@')[0]))
    for rank, old_name in enumerate(downloaded_files, start=1):
        old_path = os.path.join('submissions', old_name)
        new_name = f"{rank}_{old_name}"
        new_path = os.path.join('submissions', new_name)
        print(f"Old path: {old_path}")
        print(f"New path: {new_path}")
        if os.path.exists(old_path):
            if not os.path.exists(new_path):
                os.rename(old_path, new_path)
            else:
                print(f"File {new_name} already exists. Skipping.")
        else:
            print(f"File {old_name} does not exist.")

def main():
    data_loaded = False
    loaded_data = {}
    try:
        with open('data.txt', 'r') as file:
            loaded_data = json.load(file)
        print(loaded_data)
        data_loaded = True
    except FileNotFoundError:
        print("The file 'data.txt' does not exist.")
    
    print(f"Data loaded: {data_loaded}")
    download_next = False
    if data_loaded:
        if not input(f"Current downloaded is {loaded_data['assignments']} download next assignment {loaded_data['next_assignment']}? \n Press Enter for Next"):
            download_next = True
    
    courses = get_courses()
    print("Available courses:")
    for i, course in enumerate(courses, start=1):
        print(f"{i}. {course.get('name', 'Unknown')}")
    
    if download_next:
        selected_course = loaded_data['selected_course']
        print(f"Selected {selected_course}")
    else:
        selected_course = int(input("Select a course by entering its number: ")) - 1
    course_id = courses[selected_course]['id']
    
    assignments = get_assignments(course_id)
    print("Available assignments:")
    for i, assignment in enumerate(assignments, start=1):
        print(f"{i}. {assignment.get('name', 'Unknown')}")
    
    if download_next:
        selected_assignment = loaded_data['selected_assignment'] + 1
    else:
        selected_assignment = int(input("Select an assignment by entering its number: ")) - 1
    
    print(f"Selected {assignments[selected_assignment]}")
    assignment_id = assignments[selected_assignment]['id']
    
    sections = get_sections(course_id)
    print("Available sections:")
    for i, section in enumerate(sections, start=1):
        print(f"{i}. {section.get('name', 'Unknown')}")
    
    if download_next:
        selected_section = loaded_data['selected_section']
        print(f"Selected {selected_section}")
    else:
        selected_section = int(input("Select a section by entering its number: ")) - 1
    section_id = sections[selected_section]['id']
    print(course_id, assignment_id, section_id)
    assignment_name = assignments[selected_assignment].get('name', 'Unknown')
    downloaded_files = download_submissions(course_id, assignment_id, section_id, download_next, assignment_name)
    rename_downloaded_files(downloaded_files)
    
    data = {
        'course_id': course_id,
        'assignment_id': assignment_id,
        'selected_course': selected_course,
        'selected_assignment': selected_assignment,
        'selected_section': selected_section,
        'assignments': assignments[selected_assignment].get('name', 'Unknown'),
        'next_assignment': assignments[selected_assignment + 1].get('name', 'Unknown') if selected_assignment + 1 < len(assignments) else None
    }
    with open('data.txt', 'w') as file:
        json.dump(data, file)

if __name__ == "__main__":
    main()