# Student Performance Management System

## Project Overview
A Python and MySQL-based application to manage student information, subject marks, grades, and academic performance.

## Technologies Used
- Python
- MySQL 8.0
- MySQL Connector/Python
- SQL

## Features
- Student registration
- Duplicate roll number validation
- Subject and marks entry
- Automatic percentage calculation
- Grade calculation
- Pass/fail evaluation
- Student marksheet generation
- MySQL database integration
- Class performance summary

## Database Structure
The project uses three tables:

1. `students` – stores student details.
2. `subjects` – stores subject information.
3. `student_marks` – stores marks and connects students with subjects.

## How to Run

1. Install Python.
2. Install dependencies:

   `pip install mysql-connector-python python-dotenv`

3. Create the MySQL database using `database_schema.sql`.
4. Configure your local `.env` file with your database password.
5. Run:

   `python studentPerformace.py`

## Project Status
Completed – Initial version.