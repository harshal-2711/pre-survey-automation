#!/usr/bin/env python3

import argparse
import csv
import re
import sys
import time
from pathlib import Path

import pandas as pd
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

FORM_URL = "https://producttrialsurvey.geministudentambassador.com/"

AMBASSADOR_GID = "10223"
AMBASSADOR_EMAIL = "om2711sharma@gmail.com"

MOST_USED_AI = "Google Gemini"
USAGE_FREQUENCY = "Multiple times a day"
CONFIDENCE = "8"

PERCEPTION = {
    "AI Mode": "Very positive",
    "Gemini": "Very positive",
    "Claude": "Somewhat positive",
    "Copilot": "Somewhat positive",
    "Meta AI": "Somewhat positive",
    "ChatGPT": "Somewhat positive",
    "Perplexity": "Somewhat positive",
}

ANSWER_COLUMNS = {
    "Very positive": 1,
    "Somewhat positive": 2,
    "Somewhat negative": 3,
    "Very negative": 4,
    "Don't know / have not used": 5,
}

LOG_FIELDS = [
    "row_number",
    "name",
    "gmail",
    "status",
    "detail",
    "timestamp",
]


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

def load_log(path):
    completed = set()

    if path.exists():
        with path.open("r", newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if row.get("status") == "submitted":
                    completed.add(
                        row.get("gmail", "").strip().lower()
                    )

    return completed


def write_log(path, row_number, name, gmail, status, detail):
    new_file = not path.exists()

    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)

        if new_file:
            writer.writeheader()

        writer.writerow({
            "row_number": row_number,
            "name": name,
            "gmail": gmail,
            "status": status,
            "detail": detail,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        })


# --------------------------------------------------
# FORM HELPERS
# --------------------------------------------------

def fill_labeled_field(page, label, value):
    locator = page.get_by_label(re.compile(label, re.I))

    if locator.count() != 1:
        raise RuntimeError(
            f"Expected one field for '{label}', found {locator.count()}."
        )

    locator.fill(value)


def select_radio(scope, answer):
    locator = scope.get_by_label(answer, exact=True)

    if locator.count() == 1:
        locator.check(force=True)
    else:
        locator = scope.get_by_role(
            "radio",
            name=answer,
            exact=True
        )

        if locator.count() != 1:
            raise RuntimeError(
                f"Could not uniquely find radio answer: {answer}"
            )

        locator.check(force=True)


def select_matrix_answer(page, tool, answer):
    rows = page.locator("tr")
    matching_row = None

    for i in range(rows.count()):
        row = rows.nth(i)
        cells = row.locator("td, th")

        if cells.count() == 0:
            continue

        first_cell = cells.nth(0).inner_text().strip()

        if first_cell == tool:
            matching_row = row
            break

    if matching_row is None:
        raise RuntimeError(f"Could not find perception row: {tool}")

    column = ANSWER_COLUMNS[answer]
    cells = matching_row.locator("td, th")

    if cells.count() <= column:
        raise RuntimeError(
            f"Matrix row has insufficient columns: {tool}"
        )

    target_cell = cells.nth(column)
    radio = target_cell.locator('input[type="radio"]')

    if radio.count() == 1:
        radio.check(force=True)
    else:
        radio = target_cell.get_by_role("radio")

        if radio.count() != 1:
            raise RuntimeError(
                f"Could not find radio in {tool}: {answer}"
            )

        radio.check(force=True)

    if not radio.is_checked():
        raise RuntimeError(
            f"Selection verification failed: {tool} - {answer}"
        )

    print(f"  Selected {tool}: {answer}")


# --------------------------------------------------
# PARTICIPANT FORM
# --------------------------------------------------

def fill_participant(page, name, gmail):
    print("Filling participant details...")

    fill_labeled_field(page, r"Full Name", name)
    fill_labeled_field(page, r"Your Gmail ID", gmail)

    print("Filling ambassador details...")

    fill_labeled_field(
        page,
        r"Ambassador's GID",
        AMBASSADOR_GID
    )

    fill_labeled_field(
        page,
        r"Ambassador's Email ID",
        AMBASSADOR_EMAIL
    )

    print("Selecting survey answers...")

    select_radio(page, MOST_USED_AI)
    print(f"  Selected AI tool: {MOST_USED_AI}")

    select_radio(page, USAGE_FREQUENCY)
    print(f"  Selected frequency: {USAGE_FREQUENCY}")

    select_radio(page, CONFIDENCE)
    print(f"  Selected confidence: {CONFIDENCE}")

    print("Filling perception matrix...")

    for tool, answer in PERCEPTION.items():
        select_matrix_answer(page, tool, answer)

    print("All configured answers selected.")


# --------------------------------------------------
# CONFIRMATION
# --------------------------------------------------

def confirm_submission(page):
    success_pattern = re.compile(
        r"thanks\s+for\s+completing\s+this\s+form",
        re.I
    )

    page.get_by_text(
        success_pattern,
        exact=False
    ).first.wait_for(timeout=20000)

    return True


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--csv",
        required=True,
        help="Participant CSV file"
    )

    parser.add_argument(
        "--submit",
        action="store_true",
        help="Enable submission after review"
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=3.0
    )

    args = parser.parse_args()

    csv_path = Path(args.csv).expanduser().resolve()

    if not csv_path.exists():
        sys.exit(f"CSV not found: {csv_path}")

    df = pd.read_csv(csv_path, dtype=str).fillna("")
    df.columns = [c.strip().lower() for c in df.columns]

    if not {"name", "gmail"}.issubset(df.columns):
        sys.exit("CSV must contain name and gmail columns.")

    df["name"] = df["name"].str.strip()
    df["gmail"] = df["gmail"].str.strip()

    if ((df["name"] == "") | (df["gmail"] == "")).any():
        sys.exit("Some rows have missing names or Gmail IDs.")

    if df["gmail"].str.lower().duplicated().any():
        sys.exit("Duplicate Gmail IDs found.")

    log_path = csv_path.with_name("survey_group1_log.csv")
    completed = load_log(log_path)

    pending = [
        (i + 1, row["name"], row["gmail"])
        for i, row in df.iterrows()
        if row["gmail"].lower() not in completed
    ]

    if not pending:
        print("No pending participants.")
        return

    if not args.submit:
        pending = pending[:1]
        print("\nDRY RUN: First participant only.")
        print("No submission will be made.")

    else:
        print(f"\n{len(pending)} participants queued.")
        print(
            "Use only participant details and answers "
            "explicitly confirmed by each participant."
        )
        input("Press Enter to continue or Ctrl+C to cancel.")

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for position, (row_number, name, gmail) in enumerate(
            pending, start=1
        ):

            print(
                f"\n[{position}/{len(pending)}] "
                f"{name} - {gmail}"
            )

            try:
                # Open a fresh form for each participant.
                page.goto(
                    FORM_URL,
                    wait_until="domcontentloaded",
                    timeout=60000
                )

                page.get_by_label(
                    re.compile(r"Full Name", re.I)
                ).wait_for(timeout=30000)

                fill_participant(page, name, gmail)

                # DRY RUN
                if not args.submit:
                    screenshot = csv_path.with_name(
                        "group1_dry_run.png"
                    )

                    page.screenshot(
                        path=str(screenshot),
                        full_page=True
                    )

                    print("\nDRY RUN COMPLETED.")
                    print(f"Screenshot: {screenshot}")

                    input(
                        "Review the form. Press Enter to close browser..."
                    )
                    break

                # SUBMIT
                submit = page.get_by_role(
                    "button",
                    name=re.compile(r"^submit", re.I)
                )

                submit.click()

                print("Waiting for confirmation...")

                try:
                    confirm_submission(page)

                    write_log(
                        log_path,
                        row_number,
                        name,
                        gmail,
                        "submitted",
                        "Detected: Thanks for completing this form!"
                    )

                    print(
                        "Confirmed: Thanks for completing this form!"
                    )

                    print("Participant logged as submitted.")

                except PlaywrightTimeoutError:
                    screenshot = csv_path.with_name(
                        f"check_row_{row_number}.png"
                    )

                    page.screenshot(
                        path=str(screenshot),
                        full_page=True
                    )

                    write_log(
                        log_path,
                        row_number,
                        name,
                        gmail,
                        "check",
                        "Confirmation not detected; manual verification required"
                    )

                    print("Confirmation not detected.")
                    print(f"Inspect screenshot: {screenshot}")
                    print("Stopping to avoid possible duplicates.")

                    break

                time.sleep(max(args.delay, 0))

                print("Moving to the next participant...")

                # Next loop iteration opens a fresh form.

            except KeyboardInterrupt:
                print("\nStopped by user.")
                break

            except Exception as exc:
                screenshot = csv_path.with_name(
                    f"error_row_{row_number}.png"
                )

                try:
                    page.screenshot(
                        path=str(screenshot),
                        full_page=True
                    )
                except Exception:
                    pass

                write_log(
                    log_path,
                    row_number,
                    name,
                    gmail,
                    "error",
                    f"{exc}; screenshot: {screenshot.name}"
                )

                print(f"\nERROR: {exc}")
                print(f"Screenshot: {screenshot}")
                break

        browser.close()

    print(f"\nLog saved: {log_path}")


if __name__ == "__main__":
    main()