"""
Employee Management System - Tkinter Dashboard
Main application with Add, View, Update, Delete, Search, and more.
"""
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from datetime import datetime
import csv
import os
import database as db

# Initialize database on import
db.init_db()


class EmployeeManagementApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Employee Management System")
        self.root.geometry("1020x680")
        self.root.minsize(920, 600)
        self.root.configure(bg="#1e293b")

        # Style
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self._configure_styles()

        self._build_ui()

    def _configure_styles(self):
        """Configure ttk styles for a clean look."""
        self.style.configure(
            "Title.TLabel",
            background="#1e293b",
            foreground="#f8fafc",
            font=("Segoe UI", 18, "bold"),
        )
        self.style.configure(
            "Card.TFrame",
            background="#334155",
        )
        self.style.configure(
            "Card.TLabel",
            background="#334155",
            foreground="#e2e8f0",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "TLabel",
            background="#334155",
            foreground="#e2e8f0",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "TEntry",
            fieldbackground="#1e293b",
            foreground="#f8fafc",
            insertcolor="#f8fafc",
            font=("Segoe UI", 10),
            padding=6,
        )
        self.style.configure(
            "Accent.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 6),
        )
        self.style.map(
            "Accent.TButton",
            background=[("active", "#0ea5e9"), ("pressed", "#0284c7")],
            foreground=[("active", "white")],
        )

    def _build_ui(self):
        """Build the main UI layout."""
        # Header
        header = ttk.Frame(self.root, padding=(20, 15))
        header.pack(fill=tk.X)
        ttk.Label(header, text="Employee Management System", style="Title.TLabel").pack(anchor=tk.W)

        # Action bar: ADD and REMOVE buttons (plain tk.Button so they're always visible)
        action_bar = tk.Frame(self.root, bg="#1e293b", pady=10, padx=20)
        action_bar.pack(fill=tk.X)
        btn_font = ("Segoe UI", 11, "bold")
        add_btn = tk.Button(action_bar, text="ADD EMPLOYEE", command=self._add_employee, bg="#22c55e", fg="white", activebackground="#16a34a", activeforeground="white", font=btn_font, cursor="hand2", relief=tk.FLAT, padx=20, pady=10, bd=0, highlightthickness=0)
        add_btn.pack(side=tk.LEFT, padx=(0, 12))
        remove_btn = tk.Button(action_bar, text="REMOVE EMPLOYEE", command=self._delete_employee, bg="#ef4444", fg="white", activebackground="#dc2626", activeforeground="white", font=btn_font, cursor="hand2", relief=tk.FLAT, padx=20, pady=10, bd=0, highlightthickness=0)
        remove_btn.pack(side=tk.LEFT, padx=(0, 12))
        refresh_btn = tk.Button(action_bar, text="Refresh List", command=self._refresh_list, bg="#475569", fg="white", activebackground="#64748b", activeforeground="white", font=("Segoe UI", 10), cursor="hand2", relief=tk.FLAT, padx=14, pady=8, bd=0, highlightthickness=0)
        refresh_btn.pack(side=tk.LEFT, padx=(0, 12))
        export_btn = tk.Button(action_bar, text="Export to CSV", command=self._export_csv, bg="#0ea5e9", fg="white", activebackground="#0284c7", activeforeground="white", font=("Segoe UI", 10), cursor="hand2", relief=tk.FLAT, padx=14, pady=8, bd=0, highlightthickness=0)
        export_btn.pack(side=tk.LEFT, padx=(0, 12))
        self.count_label = tk.Label(action_bar, text="Total: 0 employees", bg="#1e293b", fg="#94a3b8", font=("Segoe UI", 10))
        self.count_label.pack(side=tk.RIGHT)

        # Main content: form left, list right
        content = ttk.Frame(self.root, padding=20)
        content.pack(fill=tk.BOTH, expand=True)

        # Left panel - Form
        left = ttk.Frame(content)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 20))

        form_frame = ttk.Frame(left, style="Card.TFrame", padding=20)
        form_frame.pack(fill=tk.X)

        ttk.Label(form_frame, text="Employee Details", style="Card.TLabel", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, pady=(0, 15))

        # Form fields (using plain tk for Entry to control bg/fg on Windows)
        fields = [
            ("Employee ID *", "emp_id"),
            ("Employee Name *", "emp_name"),
            ("Department *", "department"),
            ("Designation *", "designation"),
            ("Email *", "email"),
            ("Phone *", "phone"),
            ("Salary *", "salary"),
            ("Join Date (YYYY-MM-DD) *", "join_date"),
            ("Address", "address"),
        ]
        self.entries = {}
        entry_bg = "#1e293b"
        entry_fg = "#f8fafc"
        entry_font = ("Segoe UI", 10)

        for i, (label_text, key) in enumerate(fields):
            ttk.Label(form_frame, text=label_text, style="Card.TLabel").pack(anchor=tk.W, pady=(8 if i > 0 else 0, 2))
            entry = tk.Entry(form_frame, bg=entry_bg, fg=entry_fg, insertbackground=entry_fg, font=entry_font, width=32, relief=tk.FLAT, highlightthickness=1, highlightbackground="#475569", highlightcolor="#0ea5e9")
            entry.pack(anchor=tk.W, fill=tk.X, ipady=6, pady=(0, 6))
            self.entries[key] = entry

        # Set default join date
        self.entries["join_date"].insert(0, datetime.now().strftime("%Y-%m-%d"))

        # Buttons (form actions)
        btn_frame = ttk.Frame(form_frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0))

        ttk.Button(btn_frame, text="Add Employee", style="Accent.TButton", command=self._add_employee).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_frame, text="Update", style="Accent.TButton", command=self._update_employee).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_frame, text="Clear Form", style="Accent.TButton", command=self._clear_form).pack(side=tk.LEFT, padx=(0, 8))

        # Right panel - List and search
        right = ttk.Frame(content)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        search_frame = ttk.Frame(right)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(search_frame, text="Search:", style="TLabel").pack(side=tk.LEFT, padx=(0, 8))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self._on_search)
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, bg="#1e293b", fg="#f8fafc", insertbackground="#f8fafc", font=("Segoe UI", 10), width=25, relief=tk.FLAT, highlightthickness=1, highlightbackground="#475569")
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4, padx=(0, 8))
        clear_search_btn = tk.Button(search_frame, text="Clear search", command=self._clear_search, bg="#475569", fg="white", font=("Segoe UI", 9), cursor="hand2", relief=tk.FLAT, padx=10, pady=4)
        clear_search_btn.pack(side=tk.LEFT)

        # Treeview for employee list
        tree_frame = ttk.Frame(right)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("emp_id", "emp_name", "department", "designation", "email", "phone", "salary", "join_date")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=14, selectmode="browse")
        for col in columns:
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=100, minwidth=80)
        self.tree.column("emp_id", width=80)
        self.tree.column("emp_name", width=120)
        self.tree.column("email", width=140)
        self.tree.column("department", width=100)
        self.tree.column("designation", width=100)
        self.tree.column("phone", width=100)
        self.tree.column("salary", width=80)
        self.tree.column("join_date", width=95)

        scroll_y = ttk.Scrollbar(tree_frame)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._load_selected())

        ttk.Button(right, text="Delete Selected", style="Accent.TButton", command=self._delete_employee).pack(anchor=tk.W, pady=(10, 0))

        # Status: double-click to edit
        status = tk.Label(right, text="Tip: Double-click a row to load for editing.", bg="#1e293b", fg="#64748b", font=("Segoe UI", 9))
        status.pack(anchor=tk.W, pady=(6, 0))

        self._refresh_list()

    def _get_form_data(self):
        """Return form values as dict; empty string for missing."""
        return {key: entry.get().strip() for key, entry in self.entries.items()}

    def _validate_required(self, data):
        """Validate required fields. Returns (True, None) or (False, error_message)."""
        required = ["emp_id", "emp_name", "department", "designation", "email", "phone", "salary", "join_date"]
        for field in required:
            if not data.get(field):
                return False, f"Please fill in: {field.replace('_', ' ').title()}"
        try:
            float(data["salary"])
        except ValueError:
            return False, "Salary must be a number."
        if len(data["join_date"]) != 10 or data["join_date"].count("-") != 2:
            return False, "Join date must be YYYY-MM-DD."
        return True, None

    def _add_employee(self):
        data = self._get_form_data()
        ok, err = self._validate_required(data)
        if not ok:
            messagebox.showerror("Validation Error", err)
            return
        try:
            salary = float(data["salary"])
        except ValueError:
            messagebox.showerror("Error", "Invalid salary.")
            return
        if db.add_employee(
            data["emp_id"],
            data["emp_name"],
            data["department"],
            data["designation"],
            data["email"],
            data["phone"],
            salary,
            data["join_date"],
            data.get("address", ""),
        ):
            messagebox.showinfo("Success", "Employee added successfully.")
            self._clear_form()
            self._refresh_list()
        else:
            messagebox.showerror("Error", "Employee ID already exists.")

    def _update_employee(self):
        data = self._get_form_data()
        ok, err = self._validate_required(data)
        if not ok:
            messagebox.showerror("Validation Error", err)
            return
        try:
            salary = float(data["salary"])
        except ValueError:
            messagebox.showerror("Error", "Invalid salary.")
            return
        if db.update_employee(
            data["emp_id"],
            data["emp_name"],
            data["department"],
            data["designation"],
            data["email"],
            data["phone"],
            salary,
            data["join_date"],
            data.get("address", ""),
        ):
            messagebox.showinfo("Success", "Employee updated successfully.")
            self._clear_form()
            self._refresh_list()
        else:
            messagebox.showerror("Error", "Employee not found. Use Add to create new.")

    def _delete_employee(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select an employee to delete.")
            return
        item = self.tree.item(sel[0])
        emp_id = item["values"][0]
        if messagebox.askyesno("Confirm Delete", f"Delete employee '{emp_id}'?"):
            if db.delete_employee(emp_id):
                messagebox.showinfo("Success", "Employee deleted.")
                self._clear_form()
                self._refresh_list()
            else:
                messagebox.showerror("Error", "Could not delete employee.")

    def _clear_form(self):
        for key, entry in self.entries.items():
            entry.delete(0, tk.END)
        self.entries["join_date"].insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.tree.selection_remove(self.tree.selection())

    def _on_select(self, event):
        """Optional: highlight selection (load on double-click)."""
        pass

    def _load_selected(self):
        """Load selected row into form for editing."""
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        vals = item["values"]
        emp = db.get_employee_by_id(vals[0])
        if not emp:
            return
        self._clear_form()
        self.entries["emp_id"].insert(0, emp["emp_id"])
        self.entries["emp_name"].insert(0, emp["emp_name"])
        self.entries["department"].insert(0, emp["department"])
        self.entries["designation"].insert(0, emp["designation"])
        self.entries["email"].insert(0, emp["email"])
        self.entries["phone"].insert(0, emp["phone"])
        self.entries["salary"].insert(0, str(emp["salary"]))
        self.entries["join_date"].insert(0, emp["join_date"])
        self.entries["address"].insert(0, emp["address"] or "")

    def _on_search(self, *args):
        self._refresh_list()

    def _clear_search(self):
        if hasattr(self, "search_var"):
            self.search_var.set("")
        self._refresh_list()

    def _export_csv(self):
        employees = db.get_all_employees()
        if not employees:
            messagebox.showinfo("Export", "No employees to export.")
            return
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "employees_export.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=employees[0].keys())
            writer.writeheader()
            writer.writerows(employees)
        messagebox.showinfo("Export", f"Exported {len(employees)} employees to:\n{path}")

    def _refresh_list(self):
        query = self.search_var.get().strip() if hasattr(self, "search_var") else ""
        for row in self.tree.get_children():
            self.tree.delete(row)
        employees = db.search_employees(query) if query else db.get_all_employees()
        for emp in employees:
            self.tree.insert("", tk.END, values=(
                emp["emp_id"],
                emp["emp_name"],
                emp["department"],
                emp["designation"],
                emp["email"],
                emp["phone"],
                emp["salary"],
                emp["join_date"],
            ))
        if hasattr(self, "count_label"):
            self.count_label.config(text=f"Total: {len(employees)} employee(s)")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = EmployeeManagementApp()
    app.run()
