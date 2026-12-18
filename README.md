# AI Handwritten Evaluator

## Project Overview
AI Handwritten Evaluator is a web-based application designed to assist teachers in evaluating student answers. It compares student-entered answers with model answers and generates suggested marks and feedback.

## Objectives
- Simplify the answer evaluation process.
- Reduce manual comparison effort.
- Provide consistent evaluation suggestions.
- Help teachers identify missing concepts in student answers.

## Technologies Used
- Python
- Flask
- HTML
- CSS
- JavaScript
- Werkzeug

## Key Features
- Upload handwritten answer sheets in image or PDF format.
- Enter student answers manually.
- Compare student answers with model answers.
- Calculate text similarity.
- Identify matched and missing keywords.
- Generate suggested marks.
- Provide evaluation feedback.
- Allow teachers to verify and modify suggested marks.

## Evaluation Methodology
The application uses keyword matching and text similarity techniques to compare student-entered answers with model answers.

It uses Python's difflib library to calculate text similarity and generate evaluation suggestions.

## Workflow
1. Upload the student's answer sheet.
2. Enter the student's answer.
3. Provide the model answer.
4. Analyze keyword coverage and text similarity.
5. Generate suggested marks and feedback.
6. Teacher verifies the evaluation.

## Project Type
Hackathon Project

## Project Status
Prototype

## Future Enhancements
- Automatic handwriting recognition.
- OCR-based answer extraction.
- Advanced semantic answer evaluation.
- Improved evaluation accuracy.

## Note
The current prototype does not automatically recognize handwriting from uploaded images. Student answers are entered manually for evaluation.

## Author
Developed as a hackathon project.
