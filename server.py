import socket
import threading
import random
import csv
import os
from datetime import datetime

from config import HOST, PORT, MAX_CLIENTS
from protocol import send_message, receive_message
from questions import questions


# --------------------------------
# Quiz Configuration
# --------------------------------

QUESTIONS_PER_STUDENT = 5
RESULTS_FILE = "quiz_results.csv"


# --------------------------------
# Shared Results
# --------------------------------

results = []
results_lock = threading.Lock()


# --------------------------------
# Save Result to CSV
# --------------------------------

def save_result_to_csv(result):

    file_exists = os.path.exists(RESULTS_FILE)

    with open(
        RESULTS_FILE,
        "a",
        newline=""
    ) as file:

        writer = csv.writer(file)

        # Add headings when file is created
        if not file_exists:

            writer.writerow([
                "Student Name",
                "Quiz ID",
                "Score",
                "Percentage",
                "Status",
                "Submission Time"
            ])

        writer.writerow([
            result["name"],
            result["quiz_id"],
            result["score"],
            result["percentage"],
            result["status"],
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        ])


# --------------------------------
# Server Setup
# --------------------------------

server = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server.setsockopt(
    socket.SOL_SOCKET,
    socket.SO_REUSEADDR,
    1
)

server.bind((HOST, PORT))
server.listen(MAX_CLIENTS)


# --------------------------------
# Generate Random Quiz
# --------------------------------

def generate_quiz():

    number_of_questions = min(
        QUESTIONS_PER_STUDENT,
        len(questions)
    )

    return random.sample(
        questions,
        number_of_questions
    )


# --------------------------------
# Show Professor Results
# --------------------------------

def show_results():

    print("\n" + "=" * 75)

    print(
        "                     "
        "PROFESSOR RESULTS DASHBOARD"
    )

    print("=" * 75)

    print(
        f"{'Student':<20}"
        f"{'Score':<12}"
        f"{'Percentage':<15}"
        f"{'Status':<15}"
    )

    print("-" * 75)

    with results_lock:

        for result in results:

            print(
                f"{result['name']:<20}"
                f"{result['score']:<12}"
                f"{result['percentage']:<15}"
                f"{result['status']:<15}"
            )

    print("=" * 75)

    print(
        f"Completed Quizzes: "
        f"{len(results)}"
    )

    print("=" * 75)


# --------------------------------
# Handle Student
# --------------------------------

def handle_student(
    client_socket,
    address
):

    student_name = "Unknown"

    try:

        print(
            f"\nNew connection from "
            f"{address[0]}:"
            f"{address[1]}"
        )

        # Request student name

        send_message(
            client_socket,
            "ENTER_NAME"
        )

        student_name = receive_message(
            client_socket
        )

        if not student_name:
            return


        # Generate randomized quiz

        student_quiz = generate_quiz()

        quiz_id = (
            datetime.now()
            .strftime("%H%M%S%f")
        )


        print(
            f"Student connected: "
            f"{student_name}"
        )

        print(
            f"Generated randomized quiz "
            f"for {student_name}"
        )

        print(
            f"Quiz ID: {quiz_id}"
        )


        # Inform student about quiz

        send_message(
            client_socket,
            f"ASSIGNED_SET:"
            f"Random Quiz "
            f"{quiz_id[-4:]}"
        )


        score = 0


        # --------------------------------
        # Send Questions
        # --------------------------------

        for number, question in enumerate(
            student_quiz,
            start=1
        ):

            question_text = (

                f"Question "
                f"{number}/"
                f"{len(student_quiz)}"
                f"\n\n"

                f"{question['question']}"
                f"\n\n"

                + "\n".join(
                    question["options"]
                )
            )


            send_message(
                client_socket,
                question_text
            )


            answer = receive_message(
                client_socket
            )


            if not answer:
                return


            # Check answer

            if answer == question["answer"]:

                score += 1


            # Do not reveal correct answer

            send_message(
                client_socket,
                "Answer submitted."
            )


        # --------------------------------
        # Calculate Result
        # --------------------------------

        total_questions = len(
            student_quiz
        )

        percentage = round(
            (
                score
                / total_questions
            )
            * 100,
            2
        )


        # --------------------------------
        # Create Result Record
        # --------------------------------

        result_data = {

            "name":
                student_name,

            "quiz_id":
                quiz_id,

            "score":
                f"{score}/"
                f"{total_questions}",

            "percentage":
                f"{percentage}%",

            "status":
                "COMPLETED"
        }


        # Add to live results

        with results_lock:

            results.append(
                result_data
            )


        # Save permanently

        save_result_to_csv(
            result_data
        )


        # --------------------------------
        # Send Final Result
        # --------------------------------

        final_result = (

            "Quiz Finished!"
            "\n\n"

            f"Student: "
            f"{student_name}"
            "\n"

            f"Quiz ID: "
            f"{quiz_id}"
            "\n"

            f"Score: "
            f"{score}/"
            f"{total_questions}"
            "\n"

            f"Percentage: "
            f"{percentage}%"
        )


        send_message(
            client_socket,
            final_result
        )


        # --------------------------------
        # Professor Output
        # --------------------------------

        print(
            f"\nQuiz submitted by: "
            f"{student_name}"
        )

        print(
            f"Score: "
            f"{score}/"
            f"{total_questions}"
        )

        print(
            f"Result saved to: "
            f"{RESULTS_FILE}"
        )


        show_results()


    except Exception as e:

        print(
            f"\nError with student "
            f"{student_name}: "
            f"{e}"
        )


    finally:

        client_socket.close()

        print(
            f"\nConnection closed: "
            f"{student_name}"
        )


# --------------------------------
# Start Server
# --------------------------------

print("=" * 70)

print(
    "              "
    "CLASSROOM MCQ QUIZ SERVER"
)

print("=" * 70)

print(
    f"Server running on "
    f"{HOST}:{PORT}"
)

print(
    f"Questions in Bank: "
    f"{len(questions)}"
)

print(
    f"Questions Per Student: "
    f"{QUESTIONS_PER_STUDENT}"
)

print(
    f"Maximum Clients: "
    f"{MAX_CLIENTS}"
)

print(
    f"Results File: "
    f"{RESULTS_FILE}"
)

print(
    "\nWaiting for students "
    "to connect..."
)

print("=" * 70)


try:

    while True:

        client_socket, address = (
            server.accept()
        )

        student_thread = (
            threading.Thread(

                target=handle_student,

                args=(
                    client_socket,
                    address
                ),

                daemon=True
            )
        )

        student_thread.start()


except KeyboardInterrupt:

    print(
        "\n\nQuiz Server Stopped."
    )


finally:

    server.close()