import socket
import threading

from config import HOST, PORT, MAX_CLIENTS
from protocol import send_message, receive_message
from questions import question_sets


# --------------------------------
# Server Setup
# --------------------------------

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.setsockopt(
    socket.SOL_SOCKET,
    socket.SO_REUSEADDR,
    1
)

server.bind((HOST, PORT))

server.listen(MAX_CLIENTS)


# --------------------------------
# Question Set Assignment
# --------------------------------

set_names = list(question_sets.keys())

set_counter = 0

counter_lock = threading.Lock()


def assign_question_set():

    global set_counter

    with counter_lock:

        set_name = set_names[
            set_counter % len(set_names)
        ]

        set_counter += 1

    return set_name


# --------------------------------
# Handle Student
# --------------------------------

def handle_student(client_socket, address):

    student_name = "Unknown"

    try:

        print(
            f"\nNew connection from "
            f"{address[0]}:{address[1]}"
        )

        # Ask student name
        send_message(
            client_socket,
            "ENTER_NAME"
        )

        student_name = receive_message(
            client_socket
        )

        if not student_name:
            return

        # Assign question set
        assigned_set = assign_question_set()

        questions = question_sets[
            assigned_set
        ]

        print(
            f"Student connected: {student_name}"
        )

        print(
            f"Assigned {assigned_set} "
            f"to {student_name}"
        )

        # Inform student
        send_message(
            client_socket,
            f"ASSIGNED_SET:{assigned_set}"
        )

        score = 0

        # Send questions
        for number, question in enumerate(
            questions,
            start=1
        ):

            question_text = (
                f"Question {number}/{len(questions)}\n\n"
                f"{question['question']}\n\n"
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

            if answer == question["answer"]:

                score += 1

                send_message(
                    client_socket,
                    "Correct!"
                )

            else:

                correct_answer = question[
                    "answer"
                ]

                send_message(
                    client_socket,
                    "Incorrect! "
                    f"Correct option: "
                    f"{correct_answer}"
                )

        # Final Result
        final_result = (
            "Quiz Finished!\n\n"
            f"Student: {student_name}\n"
            f"Question Set: {assigned_set}\n"
            f"Score: {score}/{len(questions)}"
        )

        send_message(
            client_socket,
            final_result
        )

        print("\n" + "=" * 50)

        print(
            f"QUIZ SUBMITTED BY: "
            f"{student_name}"
        )

        print(
            f"QUESTION SET: "
            f"{assigned_set}"
        )

        print(
            f"SCORE: "
            f"{score}/{len(questions)}"
        )

        print("=" * 50)

    except Exception as e:

        print(
            f"\nError with student "
            f"{student_name}: {e}"
        )

    finally:

        client_socket.close()

        print(
            f"Connection closed: "
            f"{student_name}"
        )


# --------------------------------
# Start Server
# --------------------------------

print("=" * 60)
print("       CLASSROOM MCQ QUIZ SERVER")
print("=" * 60)

print(
    f"Server running on "
    f"{HOST}:{PORT}"
)

print(
    f"Available Question Sets: "
    f"{', '.join(set_names)}"
)

print(
    "\nWaiting for students to connect..."
)

print("=" * 60)


while True:

    try:

        client_socket, address = (
            server.accept()
        )

        student_thread = threading.Thread(
            target=handle_student,
            args=(
                client_socket,
                address
            ),
            daemon=True
        )

        student_thread.start()

    except KeyboardInterrupt:

        print(
            "\n\nQuiz Server Stopped."
        )

        break


server.close()