from src.database.models import Submission, Session
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QLabel, QPushButton, QWidget, QTextEdit
from PyQt5.QtWidgets import QRadioButton, QHBoxLayout
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QFrame

class AppWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Submission Reviewer")
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        
        self.sample_label = QLabel()
        self.layout.addWidget(self.sample_label)
        self.student_label = QLabel()
        self.layout.addWidget(self.student_label)
        self.h_line = QFrame()
        self.h_line.setFrameShape(QFrame.HLine)
        self.h_line.setFrameShadow(QFrame.Sunken)
        self.layout.addWidget(self.h_line)
        
        self.sample_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.student_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.copy_sample_button = QPushButton("Copy Sample Code")
        self.layout.addWidget(self.copy_sample_button)
        self.copy_sample_button.clicked.connect(self.copy_sample_to_clipboard)
        
        self.copy_student_button = QPushButton("Copy Student Code")
        self.layout.addWidget(self.copy_student_button)
        self.copy_student_button.clicked.connect(self.copy_student_to_clipboard)
        
        self.deduction_group = QHBoxLayout()
        self.deduction_buttons = []
        self.deduction_values = [0, 0.5, 1, 1.5, 2]
        for value in self.deduction_values:
            button = QRadioButton(str(value))
            self.deduction_buttons.append(button)
            self.deduction_group.addWidget(button)
        self.layout.addLayout(self.deduction_group)
        
        self.comment_box = QTextEdit()
        self.layout.addWidget(self.comment_box)
        
        self.prev_button = QPushButton("Previous")
        self.layout.addWidget(self.prev_button)
        self.prev_button.clicked.connect(self.load_previous)
        
        self.next_button = QPushButton("Next")
        self.layout.addWidget(self.next_button)
        self.next_button.clicked.connect(self.load_next)
        
        self.session = Session()
        self.current_index = 0
        self.submissions = self.session.query(Submission).order_by(Submission.sample_id).all()
        if self.submissions:
            self.load_submission()

    def copy_sample_to_clipboard(self):
        text = self.sample_label.text()
        QApplication.clipboard().setText(text)
    
    def copy_student_to_clipboard(self):
        text = self.student_label.text()
        QApplication.clipboard().setText(text)
    
    def load_submission(self):
        submission = self.submissions[self.current_index]
        if submission.sample_id is not None:
            self.sample_label.setText(f"Sample ID: {submission.sample_id}\n{submission.sample_code}")
            self.student_label.setText(submission.student_code)
            self.comment_box.setPlainText(submission.comment or '')
            if submission.deduction is not None:
                for button, value in zip(self.deduction_buttons, self.deduction_values):
                    if value == submission.deduction:
                        button.setChecked(True)
                        break
            else:
                for button in self.deduction_buttons:
                    button.setChecked(False)

    def save_current_submission(self):
        current_submission = self.submissions[self.current_index]
        current_submission.comment = self.comment_box.toPlainText()
        for button, value in zip(self.deduction_buttons, self.deduction_values):
            if button.isChecked():
                current_submission.deduction = value
                break
        else:
            current_submission.deduction = None
        self.session.commit()

    def load_previous(self):
        if self.current_index > 0:
            self.save_current_submission()
            self.current_index -= 1
            self.load_submission()

    def load_next(self):
        if self.current_index < len(self.submissions) - 1:
            self.save_current_submission()
            self.current_index += 1
            self.load_submission()

    def close_session(self):
        self.session.close()
    
    def closeEvent(self, event):
        self.save_current_submission()
        self.close_session()
        event.accept()

def main():
    app = QApplication(sys.argv)
    window = AppWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()