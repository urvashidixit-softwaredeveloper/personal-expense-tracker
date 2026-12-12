
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

# Database connection
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT,
    category TEXT,
    amount REAL,
    description TEXT,
    date TEXT
)
""")
conn.commit()


# Main window
root = tk.Tk()
root.title("Personal Expense Tracker")
root.geometry("950x650")
root.configure(bg="#f2f5fa")


# Heading
heading = tk.Label(
    root,
    text="PERSONAL EXPENSE TRACKER",
    font=("Arial", 22, "bold"),
    bg="#263b60",
    fg="white",
    pady=15
)
heading.pack(fill="x")


# Input frame
form = tk.Frame(root, bg="white", padx=20, pady=15)
form.pack(fill="x", padx=20, pady=15)

tk.Label(form, text="Transaction Type",
         bg="white").grid(row=0, column=0, padx=10, pady=8)

type_box = ttk.Combobox(
    form, values=["Income", "Expense"], state="readonly", width=18
)
type_box.grid(row=0, column=1, padx=10)
type_box.set("Expense")

tk.Label(form, text="Category",
         bg="white").grid(row=0, column=2, padx=10)

category_box = ttk.Combobox(
    form,
    values=["Salary", "Food", "Shopping", "Travel",
            "Bills", "Education", "Other"],
    state="readonly",
    width=18
)
category_box.grid(row=0, column=3, padx=10)
category_box.set("Food")

tk.Label(form, text="Amount (₹)",
         bg="white").grid(row=1, column=0, padx=10, pady=10)

amount_entry = tk.Entry(form, width=21)
amount_entry.grid(row=1, column=1, padx=10)

tk.Label(form, text="Description",
         bg="white").grid(row=1, column=2, padx=10)

description_entry = tk.Entry(form, width=21)
description_entry.grid(row=1, column=3, padx=10)


# Summary
summary = tk.Frame(root, bg="#f2f5fa")
summary.pack(fill="x", padx=20)

income_label = tk.Label(
    summary, text="Total Income: ₹0",
    font=("Arial", 13, "bold"), fg="green", bg="#f2f5fa"
)
income_label.pack(side="left", padx=30)

expense_label = tk.Label(
    summary, text="Total Expense: ₹0",
    font=("Arial", 13, "bold"), fg="red", bg="#f2f5fa"
)
expense_label.pack(side="left", padx=30)

balance_label = tk.Label(
    summary, text="Balance: ₹0",
    font=("Arial", 13, "bold"), fg="#263b60", bg="#f2f5fa"
)
balance_label.pack(side="left", padx=30)


# Table
table_frame = tk.Frame(root, bg="white")
table_frame.pack(fill="both", expand=True, padx=20, pady=15)

columns = ("ID", "Type", "Category", "Amount", "Description", "Date")

tree = ttk.Treeview(
    table_frame, columns=columns, show="headings", height=12
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=130, anchor="center")

tree.pack(fill="both", expand=True)


def update_summary():
    cursor.execute(
        "SELECT type, SUM(amount) FROM transactions GROUP BY type"
    )
    results = dict(cursor.fetchall())

    income = results.get("Income") or 0
    expense = results.get("Expense") or 0
    balance = income - expense

    income_label.config(text=f"Total Income: ₹{income:.2f}")
    expense_label.config(text=f"Total Expense: ₹{expense:.2f}")
    balance_label.config(text=f"Balance: ₹{balance:.2f}")


def load_data():
    for item in tree.get_children():
        tree.delete(item)

    cursor.execute("SELECT * FROM transactions ORDER BY id DESC")

    for row in cursor.fetchall():
        tree.insert("", "end", values=row)

    update_summary()


def add_transaction():
    trans_type = type_box.get()
    category = category_box.get()
    amount = amount_entry.get().strip()
    description = description_entry.get().strip()

    if not amount:
        messagebox.showerror("Error", "Please enter amount")
        return

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Enter a valid positive amount")
        return

    if not trans_type or not category:
        messagebox.showerror("Error", "Select type and category")
        return

    cursor.execute("""
        INSERT INTO transactions
        (type, category, amount, description, date)
        VALUES (?, ?, ?, ?, ?)
    """, (trans_type, category, amount,
          description, date.today().isoformat()))

    conn.commit()

    amount_entry.delete(0, tk.END)
    description_entry.delete(0, tk.END)

    load_data()
    messagebox.showinfo("Success", "Transaction added successfully!")


def delete_transaction():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a transaction first")
        return

    record = tree.item(selected[0])["values"]
    transaction_id = record[0]

    if messagebox.askyesno("Confirm", "Delete selected transaction?"):
        cursor.execute(
            "DELETE FROM transactions WHERE id = ?",
            (transaction_id,)
        )
        conn.commit()
        load_data()


def show_chart():
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        messagebox.showerror(
            "Missing Library",
            "Please install matplotlib using: pip install matplotlib"
        )
        return

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE type = 'Expense'
        GROUP BY category
    """)

    data = cursor.fetchall()

    if not data:
        messagebox.showinfo("Information", "No expense data available")
        return

    categories = [row[0] for row in data]
    amounts = [row[1] for row in data]

    plt.figure(figsize=(7, 5))
    plt.pie(amounts, labels=categories, autopct="%1.1f%%")
    plt.title("Expense Category Analysis")
    plt.show()


# Buttons
button_frame = tk.Frame(root, bg="#f2f5fa")
button_frame.pack(pady=10)

tk.Button(
    button_frame, text="Add Transaction",
    command=add_transaction, bg="#263b60",
    fg="white", width=18
).pack(side="left", padx=8)

tk.Button(
    button_frame, text="Delete Transaction",
    command=delete_transaction, bg="#c0392b",
    fg="white", width=18
).pack(side="left", padx=8)

tk.Button(
    button_frame, text="Show Expense Chart",
    command=show_chart, bg="#16865c",
    fg="white", width=18
).pack(side="left", padx=8)

tk.Button(
    button_frame, text="Refresh",
    command=load_data, bg="#52677f",
    fg="white", width=12
).pack(side="left", padx=8)


# Start application
load_data()
root.mainloop()

conn.close()
