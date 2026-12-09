
from database import get_connection
from mysql.connector import Error


# FUNCTION 1: STUDENT DETAILS

def studentDetails():

    StudentName = input("\nEnter student name (or stop): ").strip()

    if StudentName.lower() == "stop":
        return None

    if StudentName == "":
        print("Student name cannot be empty!")
        return studentDetails()

    while True:

        try:

            rollNO = int(input("Enter roll number: "))

            if rollNO <= 0:
                print("Roll number must be positive!")
                continue

            break

        except ValueError:
            print("Please enter a valid roll number!")

    return StudentName, rollNO


# FUNCTION 2: GRADE CALCULATION

def calculateGrade(percentage):

    if percentage >= 90:
        return "A+"

    elif percentage >= 80:
        return "A"

    elif percentage >= 70:
        return "B"

    elif percentage >= 60:
        return "C"

    elif percentage >= 50:
        return "D"

    elif percentage >= 35:
        return "E"

    else:
        return "F"


# FUNCTION 3: CHECK DUPLICATE STUDENT

def checkStudent(rollNO):

    connection = get_connection()

    if connection is None:
        return None

    try:

        cursor = connection.cursor()

        query = "SELECT roll_no FROM students WHERE roll_no = %s"

        cursor.execute(query, (rollNO,))

        student = cursor.fetchone()

        return student is not None

    except Error as e:

        print("Database Error:", e)
        return None

    finally:

        cursor.close()
        connection.close()


# FUNCTION 4: SAVE STUDENT AND MARKS INTO MYSQL

def saveStudent(StudentName, rollNO, Subjects, SubjectMarks):

    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:

        cursor = connection.cursor()

        # Insert student details

        studentQuery = """
        INSERT INTO students (roll_no, student_name)
        VALUES (%s, %s)
        """

        cursor.execute(
            studentQuery,
            (rollNO, StudentName)
        )

        # Insert subjects and marks

        for i in range(len(Subjects)):

            subjectQuery = """
            INSERT INTO subjects (subject_name)
            VALUES (%s)
            ON DUPLICATE KEY UPDATE
            subject_id = LAST_INSERT_ID(subject_id)
            """

            cursor.execute(
                subjectQuery,
                (Subjects[i],)
            )

            subjectID = cursor.lastrowid

            marksQuery = """
            INSERT INTO student_marks
            (roll_no, subject_id, marks)
            VALUES (%s, %s, %s)
            """

            cursor.execute(
                marksQuery,
                (rollNO, subjectID, SubjectMarks[i])
            )

        connection.commit()

        print("\nStudent details saved successfully in MySQL!")

        return True

    except Error as e:

        connection.rollback()

        print("\nUnable to save student records:", e)

        return False

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()


# FUNCTION 5: STUDENT MARKS

def studentMarks(StudentName, rollNO):

    SubjectMarks = []
    Subjects = []
    results = []

    totalMarks = 0
    failedSubjects = 0

    # Number of subjects

    while True:

        try:

            numberOfSubjects = int(
                input("Enter number of subjects: ")
            )

            if numberOfSubjects <= 0:
                print("Enter at least one subject!")
                continue

            break

        except ValueError:
            print("Enter a valid number!")

    # Collect subject details

    for i in range(numberOfSubjects):

        while True:

            Subject = input(
                f"Enter subject {i+1} name: "
            ).strip()

            if Subject == "":
                print("Subject name cannot be empty!")
                continue

            if Subject.lower() in [s.lower() for s in Subjects]:
                print("Subject already entered!")
                continue

            break

        # Collect marks

        while True:

            try:

                SubjectMark = int(
                    input("Enter marks (0-100): ")
                )

                if 0 <= SubjectMark <= 100:
                    break

                print("Marks must be between 0 and 100!")

            except ValueError:
                print("Please enter valid marks!")

        result = "PASS"

        if SubjectMark < 35:

            result = "FAIL"
            failedSubjects += 1

        SubjectMarks.append(SubjectMark)

        Subjects.append(Subject)

        results.append(result)

        totalMarks += SubjectMark

    # Calculate results

    percentage = totalMarks / numberOfSubjects

    if failedSubjects > 0:
        finalResult = "FAIL"
    else:
        finalResult = "PASS"

    grade = calculateGrade(percentage)

    # Display marksheet

    print("\n")

    print("=" * 55)
    print("                 STUDENT MARKSHEET")
    print("=" * 55)

    print(f"Student Name : {StudentName}")
    print(f"Roll Number  : {rollNO}")

    print("-" * 55)

    print(f"{'SUBJECT':<25}{'MARKS':>10}{'RESULT':>15}")

    print("-" * 55)

    for i in range(numberOfSubjects):

        print(
            f"{Subjects[i]:<25}"
            f"{SubjectMarks[i]:>10}"
            f"{results[i]:>15}"
        )

    print("-" * 55)

    print(f"Total Marks  : {totalMarks}/{numberOfSubjects * 100}")

    print(f"Percentage   : {percentage:.2f}%")

    print(f"Grade        : {grade}")

    print(f"Failed Subjects: {failedSubjects}")

    print(f"Final Result : {finalResult}")

    print("=" * 55)

    # Save records in MySQL

    saved = saveStudent(
        StudentName,
        rollNO,
        Subjects,
        SubjectMarks
    )

    if saved:
        print("Report saved successfully!")
    else:
        print("Report was not saved in database.")

    print("=" * 55)

    return {

        "name": StudentName,

        "roll": rollNO,

        "total": totalMarks,

        "percentage": percentage,

        "grade": grade,

        "result": finalResult

    }


# FUNCTION 6: CLASS SUMMARY

def classSummary(studentRecords):

    print("\n========== CLASS SUMMARY ==========")

    print("Total Students:", len(studentRecords))

    if studentRecords:

        classAverage = sum(
            student["percentage"]
            for student in studentRecords
        ) / len(studentRecords)

        passedStudents = sum(
            1 for student in studentRecords
            if student["result"] == "PASS"
        )

        failedStudents = len(studentRecords) - passedStudents

        topper = max(
            studentRecords,
            key=lambda s: s["percentage"]
        )

        print(f"Class Average : {classAverage:.2f}%")

        print("Passed Students:", passedStudents)

        print("Failed Students:", failedStudents)

        print("Class Topper:", topper["name"])

        print(
            f"Topper Percentage: {topper['percentage']:.2f}%"
        )

    print("=" * 40)


# MAIN PROGRAM

def main():

    studentRecords = []

    while True:

        details = studentDetails()

        if details is None:

            print("\nStudent entry stopped!")

            break

        StudentName, rollNO = details

        # Check MySQL for duplicate roll number

        exists = checkStudent(rollNO)

        if exists is None:

            print("Cannot continue without database connection.")

            break

        if exists:

            print("This roll number already exists in MySQL!")

            continue

        # Collect marks and save student

        record = studentMarks(StudentName, rollNO)

        if record is not None:

            studentRecords.append(record)

    # Display class summary

    classSummary(studentRecords)


# START APPLICATION

if __name__ == "__main__":

    main()
