# Survey Group 1 – CSV Automation

A Python + Playwright automation project for filling the Gemini Student Ambassador Product Trial Survey using participant details from a CSV file.

## 1. Features

- Reads participant names and Gmail IDs from CSV.
- Uses predefined survey answers.
- Automatically fills participant details.
- Fills Ambassador GID and Email.
- Processes participants sequentially.
- Detects successful submission.
- Maintains a submission log.
- Skips participants already marked as submitted.
- Saves screenshots for errors and confirmation issues.
- Supports Dry Run and Submit modes.

## 2. Requirements

- Python 3.9 or newer
- VS Code (recommended)
- Google Chrome / Chromium
- Internet connection

## 3. Installation

Download or clone this repository.

Open the project folder in VS Code.

Open Terminal → New Terminal.

Install the required libraries:

```powershell
pip install pandas playwright
```

Install Playwright Chromium:

```powershell
python -m playwright install chromium
```

You only need to install these once.

## 4. CSV File Setup

Keep your participant CSV file inside the project folder.

Example CSV filename:

`task 1 december - Sheet1.csv`

Your CSV must contain exactly these required columns:

```csv
name,gmail
Participant One,person1@gmail.com
Participant Two,person2@gmail.com
Participant Three,person3@gmail.com
```

### CSV Rules

- Column names must be `name` and `gmail`.
- Every participant must have a name and Gmail ID.
- Do not leave missing values.
- Duplicate Gmail IDs are not allowed.
- Save the file in CSV format.

## 5. Where to Change Ambassador GID and Email?

Open `survey_group1.py`.

Go to the **CONFIGURATION** section near the top of the file.

Find these lines:

```python
AMBASSADOR_GID = "10223"
AMBASSADOR_EMAIL = "om2711sharma@gmail.com"
```

Change the values inside quotation marks to your own details.

Example:

```python
AMBASSADOR_GID = "YOUR_GID"
AMBASSADOR_EMAIL = "your-email@gmail.com"
```

Save the file after making changes.

**Important:** You only need to change these details once. They will automatically be used for every participant processed by the script.

## 6. Predefined Survey Answers

The original script uses these predefined answers.

| Survey Question | Selected Answer |
|---|---|
| Most Used AI | Google Gemini |
| Usage Frequency | Multiple times a day |
| Confidence | 8 |
| AI Mode | Very positive |
| Gemini | Very positive |
| Claude | Somewhat positive |
| Copilot | Somewhat positive |
| Meta AI | Somewhat positive |
| ChatGPT | Somewhat positive |
| Perplexity | Somewhat positive |

These answers are configured near the top of `survey_group1.py`.

To change them, edit the following variables:

```python
MOST_USED_AI = "Google Gemini"
USAGE_FREQUENCY = "Multiple times a day"
CONFIDENCE = "8"
```

For perception answers, edit the `PERCEPTION` dictionary:

```python
PERCEPTION = {
    "AI Mode": "Very positive",
    "Gemini": "Very positive",
    "Claude": "Somewhat positive",
    "Copilot": "Somewhat positive",
    "Meta AI": "Somewhat positive",
    "ChatGPT": "Somewhat positive",
    "Perplexity": "Somewhat positive",
}
```

Use only answer options available in the actual survey.

## 7. How to Run the Script?

Open the VS Code terminal inside your project folder.

### Step 1: Dry Run

Run:

```powershell
python survey_group1.py --csv "task 1 december - Sheet1.csv"
```

Dry Run:
- Processes only the first pending participant.
- Opens the survey in Chromium.
- Fills the participant and ambassador details.
- Selects the configured survey answers.
- Saves a screenshot.
- Does not submit the form.

### Step 2: Submit Mode

Run:

```powershell
python survey_group1.py --csv "task 1 december - Sheet1.csv" --submit --delay 2
```

Submit mode:
- Reads all pending participants.
- Shows the number of participants queued.
- Asks for confirmation before starting.
- Opens a fresh survey form for each participant.
- Fills the configured details and answers.
- Clicks Submit.
- Waits for the success confirmation.
- Records the result in the log.
- Moves to the next participant after successful confirmation.

Use only participant-specific responses that have been verified and authorized by the participants.

## 8. How to Use a New CSV File?

You do not need to modify the Python code every time you receive a new participant sheet.

For example, suppose your new CSV is named:

`new_participants.csv`

Place it inside the project folder and run:

```powershell
python survey_group1.py --csv "new_participants.csv"
```

For Submit mode:

```powershell
python survey_group1.py --csv "new_participants.csv" --submit --delay 2
```

That's it!

### What needs to change when using a new CSV?

| Item | Change required? |
|---|---|
| CSV filename in command | Yes |
| CSV participant details | Yes |
| CSV column names | No |
| Python script | No |
| Ambassador GID and Email | No, unless your details change |
| Predefined answers | No, unless you want different answers |

## 9. Understanding the Delay Option

The `--delay` option controls the waiting time between successful submissions.

Example:

```powershell
python survey_group1.py --csv "participants.csv" --submit --delay 3
```

Here, the script waits approximately 3 seconds before moving to the next participant.

## 10. Submission Logs

The script automatically creates:

`survey_group1_log.csv`

It stores:

- Row number
- Participant name
- Gmail ID
- Submission status
- Additional details
- Timestamp

### Automatic Duplicate Prevention

The script checks the log before processing participants.

If a Gmail ID already has the status `submitted`, that participant is skipped.

If you use a completely new CSV, previously submitted Gmail IDs will still be skipped because the log is shared by filename location.

Do not delete the log unless you have checked the submission history.

## 11. Screenshots

The script may generate these screenshots:

| Screenshot | Purpose |
|---|---|
| `group1_dry_run.png` | Dry Run preview |
| `check_row_2.png` | Confirmation not detected |
| `error_row_2.png` | Error during processing |

Check the screenshots if something goes wrong.

## 12. Common Errors

**CSV not found**
- Check the filename.
- Make sure the CSV is in the correct folder.

**Missing columns**
- Check that your CSV contains `name` and `gmail`.

**Playwright browser error**
- Run `python -m playwright install chromium`.

**Confirmation not detected**
- Check the generated screenshot.
- Verify the website manually before retrying to avoid duplicate submissions.

**Duplicate Gmail IDs**
- Remove duplicate entries from your CSV.

## 13. Project Structure

```text
SurveyAutomation/
│
├── survey_group1.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── task 1 december - Sheet1.csv
└── survey_group1_log.csv
```

## 14. Privacy & Usage

- Do not upload real participant data to a public GitHub repository.
- Keep participant CSV files and submission logs private.
- Use participant information only with appropriate authorization.
- Verify responses before submitting.

---

**Built using Python, Pandas and Playwright.**