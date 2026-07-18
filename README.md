Multi-Client Classroom MCQ Quiz System

A Python-based client-server classroom quiz application built using **Socket Programming, Multithreading, Tkinter, and CSV storage**.

The system allows multiple students to connect to a central quiz server, receive randomized MCQ quizzes, submit their answers, and view their final scores. A dedicated Professor Dashboard provides live monitoring of student quiz progress and completed results.

---

 Features

Student Application

- Simple graphical login interface
- Connects directly to the classroom quiz server
- Randomized MCQ quiz for each student
- Multiple-choice answer selection
- Secure answer submission
- Correct answers are not revealed during the quiz
- Displays final score and percentage
- User-friendly Tkinter interface

Professor Dashboard

- Start and stop the quiz server
- Monitor students in real time
- View student quiz progress
- Track `IN PROGRESS` and `COMPLETED` status
- View completed quiz results
- Automatically refreshes live data
- Displays:
  - Total completed quizzes
  - Students currently taking the quiz
  - Class average
  - Highest score
- Open saved quiz results directly from the dashboard

Networking Features

- TCP socket communication
- Multi-client support using Python threads
- Process-to-process communication
- Custom message protocol
- Concurrent student connections
- Configurable host, port, and maximum clients

Quiz System

- Central MCQ question bank
- Random question selection
- Unique randomized quiz for each student
- Automatic scoring
- Unique Quiz ID generation
- Live question progress tracking

Result Storage

Completed quiz results are permanently stored in:

`quiz_results.csv`

The system records:

- Student Name
- Quiz ID
- Score
- Percentage
- Status
- Submission Time

Live classroom activity is tracked using:

`live_status.csv`

---

Technologies Used

- Python
- TCP Socket Programming
- Multithreading
- Tkinter
- CSV File Handling
- Git
- GitHub

---

 Project Structure

```text
MCQ_Socket_Project/
│
├── server.py
├── student_gui.py
├── professor_gui.py
├── questions.py
├── protocol.py
├── config.py
├── quiz_results.csv
├── live_status.csv
└── README.md
