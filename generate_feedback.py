from src.grading.llm_feedback import generate_all_feedback

def main():
    print("Generating feedback for all submissions...")
    generate_all_feedback()
    print("Feedback generation completed.")

if __name__ == "__main__":
    main()