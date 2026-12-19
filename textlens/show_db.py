
import sqlite3
import shutil
from datetime import datetime

DB_NAME = "history.db"


def show_database():

    con = sqlite3.connect(DB_NAME)
    cursor = con.cursor()

    cursor.execute("""
        SELECT id, filename, words, confidence
        FROM history
        ORDER BY id ASC
    """)

    rows = cursor.fetchall()
    con.close()

    width = shutil.get_terminal_size((110, 25)).columns

    print("\n" + "=" * width)
    print("                    TEXTLENS - DATABASE HISTORY")
    print("=" * width)

    if not rows:
        print("\n  No records found in database.")
        print("=" * width)
        return

    # Statistics
    total_records = len(rows)
    total_words = sum(row[2] for row in rows)
    avg_confidence = sum(row[3] for row in rows) / total_records

    print(f"\n  Total Records       : {total_records}")
    print(f"  Total Words         : {total_words}")
    print(f"  Average Confidence  : {avg_confidence:.2f}%")

    print("\n" + "-" * width)

    # Column widths
    id_width = 6
    words_width = 12
    confidence_width = 16

    fixed_width = id_width + words_width + confidence_width + 12
    filename_width = max(15, width - fixed_width)

    print(
        f"{'ID':<{id_width}}  "
        f"{'FILENAME':<{filename_width}}  "
        f"{'WORDS':>{words_width}}  "
        f"{'CONFIDENCE':>{confidence_width}}"
    )

    print("-" * width)

    # Display records
    for record_id, filename, words, confidence in rows:

        filename = str(filename)

        # Prevent long filenames from breaking table layout
        if len(filename) > filename_width:
            filename = filename[:filename_width - 3] + "..."

        print(
            f"{record_id:<{id_width}}  "
            f"{filename:<{filename_width}}  "
            f"{words:>{words_width}}  "
            f"{confidence:>{confidence_width - 1}.1f}%"
        )

        print("-" * width)

    print("\n" + "=" * width)
    print("                 END OF DATABASE RECORDS")
    print("=" * width + "\n")


if __name__ == "__main__":
    show_database()
