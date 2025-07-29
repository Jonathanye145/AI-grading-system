# 📚 Assignment Grading System

![Assignment Grading System](https://via.placeholder.com/800x400.png?text=Assignment+Grading+System)  
**🚀 Automate, Analyze, and Accelerate Your Grading Workflow**

The Assignment Grading System is a cutting-edge solution designed to streamline the grading process for Jupyter Notebook assignments. By integrating with the Canvas API, leveraging AI-driven feedback with LLaMA 3, and utilizing Abstract Syntax Tree (AST) pattern recognition, this system saves educators hours of manual effort. A modern React and Django-based web interface provides an intuitive platform for reviewing and refining grades, making it an essential tool for instructors managing large courses.

---

## 🌟 Advantages of the System

### 📥 Automated Download and Upload
- **Effortless Submission Management**: Automatically downloads student submissions from Canvas, organizing them by student ID and assignment. No more manual file handling!
- **Seamless Grade Upload**: Uploads grades and detailed feedback directly to Canvas, ensuring students receive timely, consistent results.
- **Time Savings**: Processes 130+ submissions weekly, reducing manual grading time by up to 19 hours per week.

### 🤖 AI-Driven Feedback with LLaMA 3
- **Intelligent Feedback Generation**: Uses LLaMA 3 to provide concise, constructive feedback tailored to each student’s errors, explaining root causes and suggesting fixes.
- **Efficient Error Grouping**: Groups similar mistakes using AST-based pattern recognition, generating feedback once per error pattern to avoid redundancy.
- **Actionable Insights**: Feedback highlights syntax errors, logical mistakes, and output discrepancies, empowering students to learn and improve.

### 🔍 AST-Based Pattern Recognition
- **Smart Error Clustering**: Analyzes code structure via Abstract Syntax Trees (ASTs) to identify and group similar errors across submissions, ensuring consistent grading.
- **Optimized Feedback**: Assigns a `pattern_id` to submissions with identical AST hashes, streamlining feedback generation for common mistakes.
- **Precision Grading**: Compares student code and outputs against sample solutions, accurately detecting deviations.

### 🖥️ React and Django Web Interface
- **Intuitive Manual Review**: A responsive React frontend paired with a Django backend allows instructors to view submissions, edit deductions, and refine feedback with ease.
- **Interactive Features**: Filter submissions by student, sample, or pattern ID, and update grades/comments in real-time, all saved to a SQLite database.
- **Modern Design**: Styled with Tailwind CSS for a clean, user-friendly experience, accessible on any device.

---

## 🛠️ System Organization

The system is organized into a flat file structure with dedicated folders for the Django backend and React frontend, ensuring clarity and ease of maintenance. Below is a detailed breakdown of each component and its role:

### 📂 Root Directory
- **`canvas_downloader.py`**: 📥 Handles downloading student submissions from Canvas using the API. It authenticates, fetches the latest submissions, and organizes them in the `submissions/` directory with standardized naming (e.g., `StudentName@StudentID#File.ipynb`).
- **`ast_comparison.py`**: 🔍 Preprocesses submissions by comparing student code against sample solutions using AST analysis. It identifies structural similarities, detects missing or extra cells, and flags reversed cell orders.
- **`blank_checker.py`**: ✏️ Identifies placeholder blanks (e.g., `____`) in template code, used for validating fill-in-the-blank assignments.
- **`models.py`**: 🗄️ Defines the SQLite database schema (`submissions.db`) using SQLAlchemy. The `submissions` table stores student IDs, sample IDs, code, outputs, feedback, deductions, AST hashes, and pattern IDs.
- **`grader.py`**: ✅ Executes and grades Jupyter Notebooks by comparing student outputs or code against sample solutions. Marks incorrect cells and inserts sample code for reference.
- **`llm_feedback.py`**: 🤖 Generates AI-driven feedback using LLaMA 3 for submissions with the same `sample_id` and `pattern_id`. Analyzes code differences and output discrepancies to provide tailored suggestions.
- **`canvas_uploader.py`**: 📤 Uploads final grades and feedback to Canvas, aggregating deductions and comments per student.
- **`run_grading.py`**: ⚙️ Orchestrates the entire grading pipeline, from download to upload, for a seamless end-to-end process.
- **`generate_feedback.py`**: 💬 Runs LLaMA 3 feedback generation independently, updating the database with feedback for grouped errors.

### 📂 Django Backend
- **`manage.py`**: 🚀 Entry point for running the Django application, handling server startup and migrations.
- **`settings.py`**: ⚙️ Configures Django settings, including database connections (`submissions.db`) and REST framework settings for API endpoints.
- **`urls.py`**: 🌐 Defines root URL patterns, routing API requests to the `grader_ui` app.
- **`grader_ui_models.py`**: 🗄️ Mirrors `models.py` for Django compatibility, defining the `Submission` model for database interactions.
- **`grader_ui_views.py`**: 👀 Implements API views for listing all submissions and retrieving/updating individual submission details (e.g., comments, deductions).
- **`grader_ui_urls.py`**: 🔗 Maps API endpoints (e.g., `/api/submissions/`) to views for the React frontend.
- **`grader_ui_serializers.py`**: 📋 Serializes database records into JSON for API responses, ensuring seamless data transfer to the frontend.

### 📂 React UI
- **`index.html`**: 🌍 The main HTML file, loading React, Tailwind CSS, and Axios via CDNs for simplicity. Serves as the entry point for the frontend.
- **`App.jsx`**: 🖼️ The root React component, rendering the main application layout and embedding the `SubmissionList` component.
- **`SubmissionList.jsx`**: 📜 Displays a clickable list of submissions, filtered by student, sample, or pattern ID, with a sidebar for navigation.
- **`SubmissionDetail.jsx`**: 📝 Shows detailed submission information, including code, outputs, and feedback, with editable fields for deductions and comments.
- **`static/tailwind.css`**: 🎨 Contains Tailwind CSS styles for a modern, responsive UI design.
- **`package.json`**: 📦 Defines frontend metadata, used for documentation and potential build tools.

### 📂 Other Files
- **`requirements.txt`**: 📋 Lists Python dependencies (e.g., `django`, `djangorestframework`, `transformers`) for easy setup.
- **`.gitignore`**: 🚫 Excludes temporary files, notebooks, and the database from version control.
- **`LICENSE`**: ⚖️ Specifies the MIT License for open-source usage.

---

## 🚀 How It Works
1. **Download Submissions** (`canvas_downloader.py`): 📥 Fetches Jupyter Notebooks from Canvas, renaming them for clarity.
2. **Preprocess Submissions** (`ast_comparison.py`): 🔍 Analyzes code structure to detect mismatches and prepare submissions for grading.
3. **Grade Submissions** (`grader.py`): ✅ Compares student outputs/code against samples, marking errors and storing results in `submissions.db`.
4. **Generate Feedback** (`llm_feedback.py`): 🤖 Uses LLaMA 3 to analyze errors for each unique `sample_id` and `pattern_id`, storing feedback in the database.
5. **Review Results** (React UI): 🖥️ Instructors access a web interface to view submissions, edit grades/comments, and save changes to the database.
6. **Upload Grades** (`canvas_uploader.py`): 📤 Sends final grades and feedback to Canvas, completing the grading cycle.

---

## 🔧 Setup Instructions
1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Jonathanye573/assignment-grading-system.git
   cd assignment-grading-system
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**:
   - Set the Canvas API token: `export CANVAS_API_TOKEN='your-api-token'`.
   - Update the LLaMA 3 model path in `llm_feedback.py`.
   - Ensure `submissions.db` is in the root directory.

4. **Run the Django Backend**:
   ```bash
   python manage.py runserver
   ```

5. **Serve the React Frontend**:
   ```bash
   python -m http.server 8000
   ```
   Access the UI at `http://localhost:8000`.

---

## 🎮 Usage
- **Full Pipeline**:
  ```bash
  python run_grading.py
  ```
- **Generate Feedback Only**:
  ```bash
  python generate_feedback.py
  ```
- **Individual Components**:
  - Download: `python canvas_downloader.py`
  - Preprocess: `python ast_comparison.py`
  - Grade: `python grader.py`
  - Generate Feedback: `python llm_feedback.py`
  - Upload: `python canvas_uploader.py`

---


## 📊 Database Schema
The `submissions.db` SQLite database stores:
- **id**: Unique submission identifier
- **student_id**: Student identifier from Canvas
- **sample_id**: Sample code identifier
- **sample_code**: Correct code from the sample solution
- **student_code**: Student’s submitted code
- **sample_output**: Expected output
- **student_output**: Student’s output
- **comment**: LLaMA 3-generated feedback
- **deduction**: Points deducted (e.g., 0, 0.5, 1)
- **code_hash**: MD5 hash of the student code’s AST
- **pattern_id**: Groups similar errors for efficient feedback

---

## 📜 License
MIT License

---

## 🤝 Contributing
Contributions are welcome! Fork the repository, make changes, and submit pull requests to [GitHub](https://github.com/Jonathanye573/AI-grading-system.git).

---

## 📬 Contact
For questions or feedback, reach out at [jonathan.inv@icloud.com](mailto:jonathan.inv@icloud.com).