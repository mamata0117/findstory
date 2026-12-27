"""The findstory window. Run it with: python window.py"""

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

from findstory import StoryError, find_story, hide_story


class StoryWindow:
    def __init__(self, root):
        root.title("findstory")
        self.picture = tk.StringVar()
        self.password = tk.StringVar()

        tk.Label(root, text="Picture").grid(row=0, column=0, padx=8, pady=8)
        tk.Entry(root, textvariable=self.picture, width=45).grid(row=0, column=1)
        tk.Button(root, text="Choose...", command=self.choose).grid(
            row=0, column=2, padx=8)

        tk.Label(root, text="Password").grid(row=1, column=0, padx=8)
        tk.Entry(root, textvariable=self.password, show="*", width=45).grid(
            row=1, column=1)

        tk.Label(root, text="Story").grid(row=2, column=0, padx=8)
        self.story = tk.Text(root, width=45, height=10, wrap="word")
        self.story.grid(row=2, column=1, pady=8)

        buttons = tk.Frame(root)
        buttons.grid(row=3, column=1, pady=8)
        tk.Button(buttons, text="Hide a story", command=self.hide).pack(
            side="left", padx=5)
        tk.Button(buttons, text="Find a story", command=self.find).pack(
            side="left", padx=5)
        tk.Button(buttons, text="Quit", command=root.destroy).pack(
            side="left", padx=5)

    def choose(self):
        path = filedialog.askopenfilename(title="Choose a picture")
        if path:
            self.picture.set(path)

    def hide(self):
        again = simpledialog.askstring(
            "Password", "Type the password again:", show="*")
        if again is None:
            return
        if again != self.password.get():
            messagebox.showerror("Sorry", "The two passwords are different.")
            return
        # hide_story never replaces a file, so no "replace it?" question here.
        new_path = filedialog.asksaveasfilename(
            title="Save the new picture", defaultextension=".png",
            filetypes=[("PNG picture", "*.png")], confirmoverwrite=False)
        if not new_path:
            return
        try:
            saved = hide_story(self.picture.get(), self.story.get("1.0", "end-1c"),
                               self.password.get(), new_path)
        except StoryError as error:
            messagebox.showerror("Sorry", str(error))
            return
        self.story.delete("1.0", "end")
        self.password.set("")
        messagebox.showinfo("Done", f"Your story is hidden in:\n{saved}")

    def find(self):
        try:
            story = find_story(self.picture.get(), self.password.get())
        except StoryError as error:
            messagebox.showerror("Sorry", str(error))
            return
        self.story.delete("1.0", "end")
        self.story.insert("1.0", story)


if __name__ == "__main__":
    root = tk.Tk()
    StoryWindow(root)
    root.mainloop()
