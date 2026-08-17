import tkinter as tk

root = tk.Tk()
root.title("GUI Test")
root.geometry("400x300")

label = tk.Label(root, text="Tkinter is Working!", font=("Arial", 18))
label.pack(pady=50)

root.mainloop()