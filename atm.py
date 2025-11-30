
import json
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "accounts.json")


class Account:
    """Represents a single bank account."""

    def __init__(self, number: str, pin: str, balance: float = 0.0) -> None:
        self.number = str(number)
        self.pin = str(pin)
        self.balance = float(balance)

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.balance:
            raise ValueError("Insufficient funds.")
        self.balance -= amount

    def to_dict(self) -> dict[str, float | str]:
        return {"number": self.number, "pin": self.pin, "balance": self.balance}


class AccountStorage:
    """Handles persistence of accounts in a JSON file."""

    def __init__(self, file_path: str, seed_accounts: list[Account] | None = None) -> None:
        self.file_path = file_path
        self.seed_accounts = list(seed_accounts or [])
        self._ensure_file()

    def _ensure_file(self) -> None:
        if os.path.exists(self.file_path):
            return
        accounts_dict = {acc.number: acc for acc in self.seed_accounts}
        self._write_accounts(accounts_dict)

    def load_accounts(self) -> dict[str, Account]:
        if not os.path.exists(self.file_path):
            return {}
        with open(self.file_path, "r", encoding="utf-8") as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                data = []
        accounts: dict[str, Account] = {}
        for record in data:
            account = Account(
                number=str(record["number"]),
                pin=str(record["pin"]),
                balance=float(record.get("balance", 0.0)),
            )
            accounts[account.number] = account
        return accounts

    def save_accounts(self, accounts: dict[str, Account]) -> None:
        self._write_accounts(accounts)

    def _write_accounts(self, accounts: dict[str, Account]) -> None:
        payload = [account.to_dict() for account in accounts.values()]
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)


class ATM:
    """Core ATM logic that works with authenticated accounts."""

    def __init__(self, storage: AccountStorage) -> None:
        self.storage = storage
        self.accounts = self.storage.load_accounts()
        self._current: Account | None = None

    def authenticate(self, account_number: str, pin: str) -> bool:
        account = self.accounts.get(account_number)
        if account and account.pin == pin:
            self._current = account
            return True
        return False

    def check_balance(self) -> float:
        self._require_session()
        return self._current.balance  # type: ignore[return-value]

    def deposit(self, amount: float) -> float:
        self._require_session()
        self._current.deposit(amount)  # type: ignore[arg-type]
        self.storage.save_accounts(self.accounts)
        return self._current.balance  # type: ignore[return-value]

    def withdraw(self, amount: float) -> float:
        self._require_session()
        self._current.withdraw(amount)  # type: ignore[arg-type]
        self.storage.save_accounts(self.accounts)
        return self._current.balance  # type: ignore[return-value]

    def logout(self) -> None:
        self._current = None

    def _require_session(self) -> None:
        if not self._current:
            raise RuntimeError("User not authenticated.")


def prompt_amount(action: str) -> float:
    raw_value = input(f"Enter amount to {action}: ").strip()
    try:
        amount = float(raw_value)
    except ValueError as exc:
        raise ValueError("Please enter a valid number.") from exc
    if amount <= 0:
        raise ValueError("Amount must be positive.")
    return amount


def run_cli() -> None:
    seed = [
        Account(number="1001", pin="1234", balance=500.0),
        Account(number="2002", pin="2468", balance=1500.0),
    ]
    storage = AccountStorage(DATA_FILE, seed_accounts=seed)
    atm = ATM(storage)

    print("\nWelcome to the ATM simulator!\n")

    attempts = 0
    while attempts < 3:
        account_number = input("Account number: ").strip()
        pin = input("PIN: ").strip()
        if atm.authenticate(account_number, pin):
            break
        attempts += 1
        print("Invalid account number or PIN. Try again.\n")
    else:
        print("Too many failed attempts. Exiting.")
        return

    while True:
        print(
            "\nSelect an option:\n"
            "1. Check balance\n"
            "2. Deposit\n"
            "3. Withdraw\n"
            "4. Exit\n"
        )
        choice = input("Choice: ").strip()

        try:
            if choice == "1":
                balance = atm.check_balance()
                print(f"Current balance: {balance:.2f}")
            elif choice == "2":
                amount = prompt_amount("deposit")
                balance = atm.deposit(amount)
                print(f"Deposit successful. New balance: {balance:.2f}")
            elif choice == "3":
                amount = prompt_amount("withdraw")
                balance = atm.withdraw(amount)
                print(f"Withdrawal successful. New balance: {balance:.2f}")
            elif choice == "4":
                atm.logout()
                print("Thank you for using the ATM. Goodbye!")
                break
            else:
                print("Please choose a valid option (1-4).")
        except ValueError as error:
            print(f"Error: {error}")
        except RuntimeError as error:
            print(f"Session error: {error}")


def main() -> None:
    run_cli()


if __name__ == "__main__":
    main()
