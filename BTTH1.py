from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, balance=0):
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        self.account_number = account_number
        self.owner_name = owner_name
        self.__balance = balance

    @property
    def owner_name(self):
        return self._owner_name

    @owner_name.setter
    def owner_name(self, name):
        self._owner_name = " ".join(name.split()).upper()

    @property
    def balance(self):
        return self.__balance

    def _set_balance(self, value):
        self.__balance = value

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, interest_rate, balance=0):
        super().__init__(account_number, owner_name, balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền không hợp lệ")
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền không hợp lệ")
        total = amount * 1.02
        if total > self.balance:
            raise ValueError("Không đủ số dư")
        self._set_balance(self.balance - total)
        return amount * 0.02

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, credit_limit, balance=0):
        super().__init__(account_number, owner_name, balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền không hợp lệ")
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền không hợp lệ")
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép")
        self._set_balance(self.balance - amount)


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            reward = amount * 0.01
            self._set_balance(self.balance + reward)
            return reward
        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def deposit(self, amount):
        super().deposit(amount)
        return self.cashback_reward(amount)


class VNPayGateway:
    def execute_pay(self, account, amount):
        account.withdraw(amount)
        print(f"[VNPay] Thanh toán {amount:,.0f} VND thành công.")


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        account.withdraw(amount)
        print(f"[Viettel Money] Thanh toán {amount:,.0f} VND thành công.")


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")
def print_menu():
    print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    print("1. Mở tài khoản mới")
    print("2. Xem thông tin & MRO")
    print("3. Giao dịch")
    print("4. Áp dụng lãi suất")
    print("5. Gộp & So sánh")
    print("6. Thanh toán hóa đơn")
    print("7. Thoát")
def create_account(accounts):
    print("1.Savings 2.Credit 3.Hybrid")
    t = input("Loại: ")
    acc = input("Số TK: ")
    name = input("Tên: ")
    try:
        if t == "1":
            rate = float(input("Lãi suất: "))
            account = SavingsAccount(acc, name, rate)
        elif t == "2":
            limit = float(input("Hạn mức: "))
            account = CreditAccount(acc, name, limit)
        elif t == "3":
            rate = float(input("Lãi suất: "))
            account = HybridAccount(acc, name, rate)
        else:
            print("Loại không hợp lệ")
            return None
        accounts.append(account)
        print("Mở tài khoản thành công!")
        return account
    except Exception as e:
        print(e)
        return None
def show_account(account):
    if not account:
        print("Hệ thống chưa có thông tin tài khoản.")
        return
    print("\nLoại:", type(account).__name__)
    print("Ngân hàng:", account.bank_name)
    print("Số TK:", account.account_number)
    print("Tên:", account.owner_name)
    print(f"Số dư: {account.balance:,.0f} VND")
    if isinstance(account, SavingsAccount):
        print("Lãi suất:", account.interest_rate)
    print("\nMRO:")
    for c in type(account).mro():
        print(c.__name__)


def transaction(account):
    if not account:
        print("Chưa có tài khoản")
        return

    op = input("1.Nạp 2.Rút: ")

    try:
        money = float(input("Số tiền: "))

        if op == "1":
            if isinstance(account, HybridAccount):
                reward = account.deposit(money)
                print("Nạp thành công")
                if reward:
                    print(f"Hoàn tiền: {reward:,.0f}")
            else:
                account.deposit(money)
                print("Nạp thành công")

        elif op == "2":
            if isinstance(account, SavingsAccount) and not isinstance(account, CreditAccount):
                fee = account.withdraw(money)
                print(f"Phí: {fee:,.0f}")
            else:
                account.withdraw(money)

            print("Rút thành công")

        print(f"Số dư: {account.balance:,.0f}")

    except Exception as e:
        print(e)


def apply_interest(account):
    if not account:
        print("Chưa có tài khoản")
        return

    if isinstance(account, SavingsAccount):
        interest = account.apply_interest()
        print(f"Lãi nhận: {interest:,.0f}")
        print(f"Số dư: {account.balance:,.0f}")
    else:
        print("Tài khoản không hỗ trợ.")
def compare_accounts(accounts, account):
    if not account:
        print("Chưa có tài khoản")
        return
    if len(accounts) < 2:
        print("Cần ít nhất 2 tài khoản.")
        return
    others = [a for a in accounts if a != account]
    for i, a in enumerate(others):
        print(i + 1, a.owner_name, f"{a.balance:,.0f}")
    try:
        other = others[int(input("Chọn: ")) - 1]
        print("A < B :", account < other)
        print("A + B :", f"{account + other:,.0f}")
    except Exception as e:
        print(e)
def pay_bill(account):
    if not account:
        print("Chưa có tài khoản")
        return
    print("1.VNPay")
    print("2.ViettelMoney")
    gateway = VNPayGateway() if input("Chọn: ") == "1" else ViettelMoneyGateway()
    try:
        amount = float(input("Số tiền: "))
        process_payment(gateway, account, amount)
        print(f"Số dư: {account.balance:,.0f}")
    except Exception as e:
        print(e)
def main():
    accounts = []
    current_account = None

    while True:
        print_menu()
        choice = input("Chọn: ")

        if choice == "1":
            account = create_account(accounts)
            if account:
                current_account = account

        elif choice == "2":
            show_account(current_account)

        elif choice == "3":
            transaction(current_account)

        elif choice == "4":
            apply_interest(current_account)

        elif choice == "5":
            compare_accounts(accounts, current_account)

        elif choice == "6":
            pay_bill(current_account)

        elif choice == "7":
            print("Cảm ơn đã sử dụng!")
            break

        else:
            print("Lựa chọn không hợp lệ")


if __name__ == "__main__":
    main()