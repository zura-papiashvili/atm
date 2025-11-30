# ATM Simulator (Python OOP)

This simple console application demonstrates how an ATM might handle common banking operations such as viewing a balance, depositing funds, and withdrawing funds. Account information is stored in a JSON file, making it easy to inspect or extend the data.

## Features
- Object-oriented design with dedicated classes for `Account`, `AccountStorage`, and `ATM` logic.
- JSON-backed persistence (`accounts.json`) so balances survive between runs.
- Simple CLI workflow with authentication, deposit, withdraw, and balance inquiry.

## Getting Started
1. Ensure Python 3.10+ is installed and available in your `PATH`.
2. Open a terminal in the project folder and run:
   ```bash
   python atm.py
   ```
3. Log in with one of the seeded accounts:
   - Account `100`, PIN `1234`
   - Account `2002`, PIN `2468`

## Data Storage
- The first run seeds `accounts.json` with the sample accounts listed above.
- Every deposit or withdrawal updates the same file, so balances persist between sessions.
- You can add more accounts by editing `accounts.json` (just keep the fields `number`, `pin`, and `balance`).

## Extending the App
The code is intentionally straightforward so you can:
- Introduce new operations (transfers, PIN change, etc.).
- Replace the JSON storage with a database layer.
- Wrap the CLI with a GUI or web interface while reusing the `ATM` class.
