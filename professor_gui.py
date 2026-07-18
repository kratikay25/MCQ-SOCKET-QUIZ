import csv
import os
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, messagebox

RESULTS_FILE = "quiz_results.csv"


class ProfessorDashboard:

    def __init__(self, root):
        self.root = root
        self.root.title("Professor Quiz Dashboard")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)

        self.server_process = None

        # Theme
        self.BG = "#F4F6F8"
        self.CARD = "#FFFFFF"
        self.TEXT = "#1F2937"
        self.MUTED = "#6B7280"

        self.root.configure(bg=self.BG)

        self.build_interface()
        self.load_results()
        self.auto_refresh()

        # Properly stop server when dashboard closes
        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )


    # ==========================================
    # BUILD INTERFACE
    # ==========================================

    def build_interface(self):

        # HEADER

        header = tk.Frame(
            self.root,
            bg=self.BG
        )

        header.pack(
            fill="x",
            padx=40,
            pady=(30, 15)
        )

        tk.Label(
            header,
            text="PROFESSOR QUIZ DASHBOARD",
            font=("Arial", 26, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack()

        tk.Label(
            header,
            text="Live Classroom Quiz Management & Results",
            font=("Arial", 13),
            bg=self.BG,
            fg=self.MUTED
        ).pack(pady=5)


        # ==========================================
        # STATISTICS
        # ==========================================

        stats_frame = tk.Frame(
            self.root,
            bg=self.BG
        )

        stats_frame.pack(
            fill="x",
            padx=40,
            pady=10
        )

        # Completed

        completed_card = tk.Frame(
            stats_frame,
            bg=self.CARD,
            padx=40,
            pady=20
        )

        completed_card.pack(
            side="left",
            expand=True,
            fill="x",
            padx=10
        )

        tk.Label(
            completed_card,
            text="Completed Quizzes",
            font=("Arial", 12),
            bg=self.CARD,
            fg=self.MUTED
        ).pack()

        self.completed_label = tk.Label(
            completed_card,
            text="0",
            font=("Arial", 28, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        )

        self.completed_label.pack()


        # Average

        average_card = tk.Frame(
            stats_frame,
            bg=self.CARD,
            padx=40,
            pady=20
        )

        average_card.pack(
            side="left",
            expand=True,
            fill="x",
            padx=10
        )

        tk.Label(
            average_card,
            text="Class Average",
            font=("Arial", 12),
            bg=self.CARD,
            fg=self.MUTED
        ).pack()

        self.average_label = tk.Label(
            average_card,
            text="0%",
            font=("Arial", 28, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        )

        self.average_label.pack()


        # Highest

        highest_card = tk.Frame(
            stats_frame,
            bg=self.CARD,
            padx=40,
            pady=20
        )

        highest_card.pack(
            side="left",
            expand=True,
            fill="x",
            padx=10
        )

        tk.Label(
            highest_card,
            text="Highest Score",
            font=("Arial", 12),
            bg=self.CARD,
            fg=self.MUTED
        ).pack()

        self.highest_label = tk.Label(
            highest_card,
            text="0%",
            font=("Arial", 28, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        )

        self.highest_label.pack()


        # ==========================================
        # SERVER STATUS
        # ==========================================

        status_frame = tk.Frame(
            self.root,
            bg=self.BG
        )

        status_frame.pack(pady=5)

        tk.Label(
            status_frame,
            text="Quiz Server:",
            font=("Arial", 12, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(side="left")

        self.server_status = tk.Label(
            status_frame,
            text="● OFFLINE",
            font=("Arial", 12, "bold"),
            bg=self.BG,
            fg="#DC2626"
        )

        self.server_status.pack(
            side="left",
            padx=10
        )


        # ==========================================
        # RESULTS TABLE
        # ==========================================

        table_card = tk.Frame(
            self.root,
            bg=self.CARD
        )

        table_card.pack(
            fill="both",
            expand=True,
            padx=50,
            pady=20
        )

        columns = (
            "student",
            "quiz_id",
            "score",
            "percentage",
            "status",
            "time"
        )

        self.table = ttk.Treeview(
            table_card,
            columns=columns,
            show="headings"
        )

        headings = {
            "student": "Student",
            "quiz_id": "Quiz ID",
            "score": "Score",
            "percentage": "Percentage",
            "status": "Status",
            "time": "Submission Time"
        }

        for column, heading in headings.items():
            self.table.heading(
                column,
                text=heading
            )

        self.table.column(
            "student",
            width=140
        )

        self.table.column(
            "quiz_id",
            width=150
        )

        self.table.column(
            "score",
            width=90,
            anchor="center"
        )

        self.table.column(
            "percentage",
            width=110,
            anchor="center"
        )

        self.table.column(
            "status",
            width=110,
            anchor="center"
        )

        self.table.column(
            "time",
            width=170
        )

        scrollbar = ttk.Scrollbar(
            table_card,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(15, 0),
            pady=15
        )

        scrollbar.pack(
            side="right",
            fill="y",
            padx=(0, 15),
            pady=15
        )


        # ==========================================
        # BUTTONS
        # ==========================================

        button_frame = tk.Frame(
            self.root,
            bg=self.BG
        )

        button_frame.pack(
            pady=(0, 25)
        )

        self.server_button = tk.Button(
            button_frame,
            text="Start Quiz Server",
            font=("Arial", 12, "bold"),
            width=18,
            command=self.toggle_server
        )

        self.server_button.pack(
            side="left",
            padx=8,
            ipady=7
        )

        tk.Button(
            button_frame,
            text="Refresh Results",
            font=("Arial", 12, "bold"),
            width=16,
            command=self.load_results
        ).pack(
            side="left",
            padx=8,
            ipady=7
        )

        tk.Button(
            button_frame,
            text="Open Results CSV",
            font=("Arial", 12),
            width=16,
            command=self.open_results
        ).pack(
            side="left",
            padx=8,
            ipady=7
        )


    # ==========================================
    # LOAD RESULTS
    # ==========================================

    def load_results(self):

        for row in self.table.get_children():
            self.table.delete(row)

        if not os.path.exists(RESULTS_FILE):

            self.completed_label.config(text="0")
            self.average_label.config(text="0%")
            self.highest_label.config(text="0%")

            return

        results = []

        try:

            with open(
                RESULTS_FILE,
                "r",
                newline=""
            ) as file:

                reader = csv.DictReader(file)

                for row in reader:

                    results.append(row)

                    self.table.insert(
                        "",
                        "end",
                        values=(
                            row["Student Name"],
                            row["Quiz ID"],
                            row["Score"],
                            row["Percentage"],
                            row["Status"],
                            row["Submission Time"]
                        )
                    )

        except Exception as e:

            messagebox.showerror(
                "Results Error",
                f"Unable to read results:\n{e}"
            )

            return


        # Statistics

        percentages = []

        for result in results:

            try:

                value = float(
                    result[
                        "Percentage"
                    ].replace("%", "")
                )

                percentages.append(value)

            except (ValueError, KeyError):

                pass


        completed = len(results)

        if percentages:

            average = round(
                sum(percentages)
                / len(percentages),
                1
            )

            highest = max(percentages)

        else:

            average = 0
            highest = 0


        self.completed_label.config(
            text=str(completed)
        )

        self.average_label.config(
            text=f"{average}%"
        )

        self.highest_label.config(
            text=f"{highest}%"
        )


    # ==========================================
    # SERVER CONTROL
    # ==========================================

    def toggle_server(self):

        if (
            self.server_process is None
            or self.server_process.poll()
            is not None
        ):

            self.start_server()

        else:

            self.stop_server()


    def start_server(self):

        try:

            self.server_process = subprocess.Popen(
                [
                    sys.executable,
                    "server.py"
                ]
            )

            # Give server a moment to start
            self.root.after(
                700,
                self.check_server_started
            )

        except Exception as e:

            messagebox.showerror(
                "Server Error",
                f"Unable to start server:\n{e}"
            )


    def check_server_started(self):

        if (
            self.server_process
            and self.server_process.poll()
            is None
        ):

            self.server_button.config(
                text="Stop Quiz Server"
            )

            self.server_status.config(
                text="● ONLINE",
                fg="#16A34A"
            )

        else:

            self.server_process = None

            messagebox.showerror(
                "Server Error",
                "The server could not start.\n\n"
                "Make sure another server is not already "
                "running on port 5000."
            )


    def stop_server(self):

        if self.server_process:

            self.server_process.terminate()

            try:

                self.server_process.wait(
                    timeout=3
                )

            except subprocess.TimeoutExpired:

                self.server_process.kill()

            self.server_process = None


        self.server_button.config(
            text="Start Quiz Server"
        )

        self.server_status.config(
            text="● OFFLINE",
            fg="#DC2626"
        )


    # ==========================================
    # OPEN RESULTS
    # ==========================================

    def open_results(self):

        if not os.path.exists(
            RESULTS_FILE
        ):

            messagebox.showwarning(
                "No Results",
                "No quiz results are available yet."
            )

            return


        try:

            if sys.platform == "darwin":

                subprocess.Popen(
                    [
                        "open",
                        RESULTS_FILE
                    ]
                )

            elif os.name == "nt":

                os.startfile(
                    RESULTS_FILE
                )

            else:

                subprocess.Popen(
                    [
                        "xdg-open",
                        RESULTS_FILE
                    ]
                )

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Unable to open results:\n{e}"
            )


    # ==========================================
    # AUTO REFRESH
    # ==========================================

    def auto_refresh(self):

        self.load_results()

        self.root.after(
            2000,
            self.auto_refresh
        )


    # ==========================================
    # CLOSE APPLICATION
    # ==========================================

    def close_application(self):

        if (
            self.server_process
            and self.server_process.poll()
            is None
        ):

            self.server_process.terminate()

        self.root.destroy()


# ==============================================
# START APPLICATION
# ==============================================

if __name__ == "__main__":

    root = tk.Tk()

    app = ProfessorDashboard(
        root
    )

    root.mainloop()