import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import calendar
from datetime import datetime

# Define the costs and weight categories
training_plans = {
    "Beginner": 10000.00,
    "Intermediate": 12500.00,
    "Elite": 14000.00
}

private_tuition_per_hour = 3786.00
competition_entry_fee = 8000.00

# Updated weight categories with "Heavyweight" for over 100 kg
weight_categories = {
    "Heavyweight": 101,  # Heavyweight starts from 101 kg and above
    "Light-Heavyweight": 100,
    "Middleweight": 90,
    "Light-Middleweight": 81,
    "Lightweight": 73,
    "Flyweight": 66
}

# Function to calculate costs
def calculate_costs():
    try:
        name = name_entry.get()
        training_plan = training_plan_var.get()
        current_weight = float(current_weight_entry.get())
        weight_category = weight_category_var.get()
        competitions = competition_details.get("competitions", [])
        private_coaching_hours = int(private_coaching_hours_entry.get())

        # Validate private coaching hours
        if private_coaching_hours > 20:  # 5 hours per week * 4 weeks
            messagebox.showerror("Input Error", "Private coaching hours cannot exceed 20 hours per month.")
            return

        # Validate competition entry eligibility
        if training_plan == "Beginner" and len(competitions) > 0:
            messagebox.showerror("Input Error", "Only Intermediate and Elite athletes can enter competitions.")
            return

        # Determine the training cost (apply different rates for future months)
        current_month = datetime.now().month
        training_cost = 0

        # Assuming 4 weeks per month and a fee change per month
        if training_plan == "Beginner":
            training_cost = training_plans["Beginner"] * 4
        elif training_plan == "Intermediate":
            training_cost = training_plans["Intermediate"] * 4
        elif training_plan == "Elite":
            training_cost = training_plans["Elite"] * 4
        
        # Check the competition months to adjust the training fee
        for comp in competitions:
            comp_date = datetime.strptime(comp['date'], "%Y-%m-%d")
            comp_month = comp_date.month

            # If competition month is ahead of the current month, apply the corresponding month's training fee
            if comp_month > current_month:
                if training_plan == "Beginner":
                    training_cost = training_plans["Beginner"] * 4
                elif training_plan == "Intermediate":
                    training_cost = training_plans["Intermediate"] * 4
                elif training_plan == "Elite":
                    training_cost = training_plans["Elite"] * 4

        # Calculate other costs
        private_coaching_cost = private_coaching_hours * private_tuition_per_hour
        competition_cost = len(competitions) * competition_entry_fee
        total_cost = training_cost + private_coaching_cost + competition_cost

        weight_diff = current_weight - weight_categories[weight_category]

        result = f"Athlete Name: {name}\n"
        result += f"Itemized Costs:\n"
        result += f"  Training Cost: {training_cost:.2f} LKR\n"
        result += f"  Private Coaching Cost: {private_coaching_cost:.2f} LKR\n"
        result += f"  Competition Cost: {competition_cost:.2f} LKR\n"
        result += f"Total Cost: {total_cost:.2f} LKR\n"
        if weight_diff > 0:
            result += f"Current weight is {weight_diff:.2f} kg above the competition weight category."
        else:
            result += f"Current weight is {-weight_diff:.2f} kg below the competition weight category."

        if competitions:
            result += "\nCompetitions Details:\n"
            for comp in competitions:
                result += f"  {comp['name']} on {comp['date']} - Entry Fee: {competition_entry_fee:.2f} LKR\n"

        result_text.delete(1.0, tk.END)
        result_text.insert(tk.END, result)
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numeric values for weight, competitions, and private coaching hours.")

# Function to print the output to a PDF
def print_to_pdf():
    output = result_text.get(1.0, tk.END)
    if output.strip():
        pdf_filename = "athlete_info.pdf"
        c = canvas.Canvas(pdf_filename, pagesize=letter)
        c.drawString(100, 750, "Athlete Information")
        text = c.beginText(100, 730)
        for line in output.split('\n'):
            text.textLine(line)
        c.drawText(text)
        c.save()
        messagebox.showinfo("PDF Created", f"Output has been printed to {pdf_filename}")
    else:
        messagebox.showerror("No Output", "There is no output to print.")

# Add new competition details
def add_competition():
    competition_name = competition_name_entry.get()
    competition_date = competition_date_entry.get()
    
    if competition_name and competition_date:
        competition_details["competitions"].append({"name": competition_name, "date": competition_date})
        competition_name_entry.delete(0, tk.END)
        competition_date_entry.delete(0, tk.END)
        messagebox.showinfo("Competition Added", f"Competition '{competition_name}' added successfully.")
    else:
        messagebox.showerror("Input Error", "Please provide both competition name and date.")

# Create the main window
root = tk.Tk()
root.title("North Sussex Judo Program")
root.geometry("600x650")

# Create and place the widgets
ttk.Label(root, text="Athlete Name:").grid(column=0, row=0, padx=10, pady=5, sticky=tk.W)
name_entry = ttk.Entry(root)
name_entry.grid(column=1, row=0, padx=10, pady=5)

ttk.Label(root, text="Training Plan:").grid(column=0, row=1, padx=10, pady=5, sticky=tk.W)
training_plan_var = tk.StringVar()
training_plan_menu = ttk.Combobox(root, textvariable=training_plan_var)
training_plan_menu['values'] = list(training_plans.keys())
training_plan_menu.grid(column=1, row=1, padx=10, pady=5)

ttk.Label(root, text="Current Weight (kg):").grid(column=0, row=2, padx=10, pady=5, sticky=tk.W)
current_weight_entry = ttk.Entry(root)
current_weight_entry.grid(column=1, row=2, padx=10, pady=5)

ttk.Label(root, text="Competition Weight Category:").grid(column=0, row=3, padx=10, pady=5, sticky=tk.W)
weight_category_var = tk.StringVar()
weight_category_menu = ttk.Combobox(root, textvariable=weight_category_var)
weight_category_menu['values'] = list(weight_categories.keys())
weight_category_menu.grid(column=1, row=3, padx=10, pady=5)

ttk.Label(root, text="Private Coaching Hours:").grid(column=0, row=4, padx=10, pady=5, sticky=tk.W)
private_coaching_hours_entry = ttk.Entry(root)
private_coaching_hours_entry.grid(column=1, row=4, padx=10, pady=5)

# Competition Details Section
competition_details = {"competitions": []}
ttk.Label(root, text="Competition Name:").grid(column=0, row=5, padx=10, pady=5, sticky=tk.W)
competition_name_entry = ttk.Entry(root)
competition_name_entry.grid(column=1, row=5, padx=10, pady=5)

ttk.Label(root, text="Competition Date (e.g., 2024-12-01):").grid(column=0, row=6, padx=10, pady=5, sticky=tk.W)
competition_date_entry = ttk.Entry(root)
competition_date_entry.grid(column=1, row=6, padx=10, pady=5)

add_competition_button = ttk.Button(root, text="Add Competition", command=add_competition)
add_competition_button.grid(column=0, row=7, columnspan=2, pady=10)

# Action buttons
calculate_button = ttk.Button(root, text="Calculate Costs", command=calculate_costs)
calculate_button.grid(column=0, row=8, columnspan=2, pady=10)

result_text = ScrolledText(root, width=50, height=10)
result_text.grid(column=0, row=9, columnspan=2, padx=10, pady=10)

print_button = ttk.Button(root, text="Print to PDF", command=print_to_pdf)
print_button.grid(column=0, row=10, columnspan=2, pady=10)

# Run the application
root.mainloop()
