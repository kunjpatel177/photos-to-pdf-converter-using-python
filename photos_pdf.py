import os
from tkinter import Tk, filedialog, messagebox, Label, Button, Frame, Canvas, Scrollbar, BooleanVar, Checkbutton, simpledialog
from tkinterdnd2 import TkinterDnD, DND_FILES
from PIL import Image, ImageTk

class ImageToPDFConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Image to PDF Converter")
        self.root.geometry("1000x900")
        self.image_paths = []
        self.image_vars = {}  # BooleanVar for checkboxes
        self.image_thumbnails = {}  # Keep thumbnails to prevent GC

        # Drag & Drop Frame
        self.drop_frame = Frame(root, width=750, height=200, bg="#57ed75", relief="solid", bd=2)
        self.drop_frame.pack(pady=10)
        self.drop_frame.pack_propagate(False)

        self.label = Label(self.drop_frame, text="Drag and drop images here", bg="#57ed75", font=("Arial", 16, "bold"))
        self.label.pack(expand=True)

        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind('<<Drop>>', self.drop_files)

        # Buttons
        self.select_button = Button(root, text="Select Images", command=self.select_files, bg="#f80000", fg="white", font=("Arial", 12, "bold"))
        self.select_button.pack(pady=5)

        self.convert_button = Button(root, text="Convert to PDF", command=self.convert_to_pdf, bg="#3100f7", fg="white", font=("Arial", 12, "bold"))
        self.convert_button.pack(pady=5)

        self.remove_button = Button(root, text="Remove Selected Images", command=self.remove_selected_images, bg="#663e03", fg="white", font=("Arial", 12, "bold"))
        self.remove_button.pack(pady=5)

        self.up_button = Button(root, text="Move Up", command=self.move_up, bg="#007204", fg="white", font=("Arial", 12, "bold"))
        self.up_button.pack(pady=5)

        self.down_button = Button(root, text="Move Down", command=self.move_down, bg="#7d007b", fg="white", font=("Arial", 12, "bold"))
        self.down_button.pack(pady=5)

        self.clear_button = Button(root, text="Clear All Images", command=self.clear_all_images, bg="#230202", fg="white", font=("Arial", 12, "bold"))
        self.clear_button.pack(pady=5)

        # Label to show number of images added
        self.count_label = Label(root, text="Images Added: 0", font=("Arial", 12, "bold"), fg="#333")
        self.count_label.pack(pady=5)

        # Scrollable frame for image list
        self.list_frame = Frame(root)
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas = Canvas(self.list_frame)
        self.scrollbar = Scrollbar(self.list_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Mouse wheel scrolling
        def _on_mousewheel(event):
            if os.name == 'nt':  # Windows
                self.canvas.yview_scroll(-1 * int(event.delta / 120), "units")
            else:  # Mac/Linux
                self.canvas.yview_scroll(-1 * int(event.delta), "units")

        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

    def update_count(self):
        self.count_label.config(text=f"Images Added: {len(self.image_paths)}")
        self.update_list()

    def update_list(self):
        # Clear previous list
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.image_vars.clear()
        self.image_thumbnails.clear()

        for idx, path in enumerate(self.image_paths, start=1):
            var = BooleanVar()
            self.image_vars[path] = var

            # Load thumbnail
            try:
                img = Image.open(path)
                img.thumbnail((250, 250))  # Thumbnail size
                thumb = ImageTk.PhotoImage(img)
                self.image_thumbnails[path] = thumb
            except Exception:
                thumb = None

            row_frame = Frame(self.scrollable_frame)
            row_frame.pack(fill="x", padx=5, pady=2)

            if thumb:
                thumb_label = Label(row_frame, image=thumb)
                thumb_label.pack(side="left", padx=5)

            text = f"{idx}. {os.path.basename(path)}  →  {path}"
            chk = Checkbutton(row_frame, text=text, variable=var, anchor="w", justify="left", fg="blue", wraplength=500, font=("Arial", 12))
            chk.pack(side="left", fill="x", expand=True)

    def drop_files(self, event):
        files = self.root.tk.splitlist(event.data)
        added_count = 0
        for f in files:
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff", ".tif", ".webp")) and f not in self.image_paths:
                self.image_paths.append(f)
                added_count += 1
        if added_count > 0:
            self.update_count()
            messagebox.showinfo("Files Added", f"{added_count} file(s) added.")

    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.tif *.webp")]
        )
        added_count = 0
        for f in files:
            if f not in self.image_paths:
                self.image_paths.append(f)
                added_count += 1
        if added_count > 0:
            self.update_count()
            messagebox.showinfo("Files Added", f"{added_count} file(s) added.")

    def remove_selected_images(self):
        selected_paths = [p for p, var in self.image_vars.items() if var.get()]
        if selected_paths:
            confirm = messagebox.askyesno("Remove Selected Images", f"Do you want to remove {len(selected_paths)} selected image(s)?")
            if confirm:
                for path in selected_paths:
                    self.image_paths.remove(path)
                self.update_count()
        else:
            messagebox.showwarning("Warning", "No images selected to remove.")

    '''def move_up(self):
        # Move all selected images one step up
        for i in range(1, len(self.image_paths)):
            path = self.image_paths[i]
            if self.image_vars[path].get():
                self.image_paths[i], self.image_paths[i-1] = self.image_paths[i-1], self.image_paths[i]
        self.update_count()

    def move_down(self):
        # Move all selected images one step down
        for i in range(len(self.image_paths)-2, -1, -1):
            path = self.image_paths[i]
            if self.image_vars[path].get():
                self.image_paths[i], self.image_paths[i+1] = self.image_paths[i+1], self.image_paths[i]
        self.update_count()'''

    def move_up(self):
        selected_paths = [p for p, var in self.image_vars.items() if var.get()]
        if not selected_paths:
            messagebox.showwarning("Warning", "No images selected to move.")
            return

        steps = simpledialog.askinteger("Move Up", "Enter number of steps to move up:", minvalue=1)
        if not steps:  # User cancelled
            return

        for _ in range(steps):
            for i in range(1, len(self.image_paths)):
                path = self.image_paths[i]
                if path in selected_paths:
                    self.image_paths[i], self.image_paths[i-1] = self.image_paths[i-1], self.image_paths[i]
        self.update_count()

    def move_down(self):
        selected_paths = [p for p, var in self.image_vars.items() if var.get()]
        if not selected_paths:
            messagebox.showwarning("Warning", "No images selected to move.")
            return

        steps = simpledialog.askinteger("Move Down", "Enter number of steps to move down:", minvalue=1)
        if not steps:  # User cancelled
            return

        for _ in range(steps):
            for i in range(len(self.image_paths)-2, -1, -1):
                path = self.image_paths[i]
                if path in selected_paths:
                    self.image_paths[i], self.image_paths[i+1] = self.image_paths[i+1], self.image_paths[i]
        self.update_count()

    def clear_all_images(self):
        if self.image_paths:
            confirm = messagebox.askyesno("Clear All", "Are you sure you want to remove all images?")
            if confirm:
                self.image_paths.clear()
                self.update_count()
        else:
            messagebox.showwarning("Warning", "No images to clear.")

    def convert_to_pdf(self):
        if len(self.image_paths) == 0:
            messagebox.showwarning("Warning", "Please add at least one image.")
            return

        images = []
        for path in self.image_paths:
            img = Image.open(path).convert("RGB")
            images.append(img)

        save_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            title="Save PDF As"
        )

        if save_path:
            images[0].save(save_path, save_all=True, append_images=images[1:])
            messagebox.showinfo("Success", f"PDF saved as {save_path}")
            self.root.destroy()  # Close window after success

if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = ImageToPDFConverter(root)
    root.mainloop()








'''
import os
from tkinter import Tk, filedialog, messagebox, Label, Button, Frame, Canvas, Scrollbar
from tkinterdnd2 import TkinterDnD, DND_FILES
from PIL import Image

class ImageToPDFConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Image to PDF Converter")
        self.root.geometry("1000x700")
        self.image_paths = []

        # Frame for Drag & Drop area
        self.drop_frame = Frame(root, width=750, height=300, bg="#57ed75", relief="solid", bd=2)
        self.drop_frame.pack(pady=10)
        self.drop_frame.pack_propagate(False)  # Prevent shrinking

        self.label = Label(self.drop_frame, text="Drag and drop images here", bg="#57ed75", font=("Arial", 16, "bold"))
        self.label.pack(expand=True)

        # Enable drag & drop
        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind('<<Drop>>', self.drop_files)

        # Buttons
        self.select_button = Button(root, text="Select Images", command=self.select_files, bg="#f80000", fg="white", font=("Arial", 12, "bold"))
        self.select_button.pack(pady=5)

        self.convert_button = Button(root, text="Convert to PDF", command=self.convert_to_pdf, bg="#3100f7", fg="white", font=("Arial", 12, "bold"))
        self.convert_button.pack(pady=5)

        # Label to show number of images added
        self.count_label = Label(root, text="Images Added: 0", font=("Arial", 12, "bold"), fg="#333")
        self.count_label.pack(pady=5)

        # Scrollable frame to show image names and paths
        self.list_frame = Frame(root)
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas = Canvas(self.list_frame)
        self.scrollbar = Scrollbar(self.list_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def update_count(self):
        self.count_label.config(text=f"Images Added: {len(self.image_paths)}")
        self.update_list()

    def update_list(self):
        # Clear previous list
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        # Add updated list
        for idx, path in enumerate(self.image_paths, start=1):
            text = f"{idx}. {os.path.basename(path)}  →  {path}"
            Label(self.scrollable_frame, text=text, anchor="w", justify="left").pack(fill="x", padx=5, pady=2)

    def drop_files(self, event):
        files = self.root.tk.splitlist(event.data)
        added_count = 0
        for f in files:
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff", ".tif", ".webp", ".heic")) and f not in self.image_paths:
                self.image_paths.append(f)
                added_count += 1
        if added_count > 0:
            self.update_count()
            messagebox.showinfo("Files Added", f"{added_count} file(s) added.")

    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.tif *.webp *.heic")]
        )
        added_count = 0
        for f in files:
            if f not in self.image_paths:
                self.image_paths.append(f)
                added_count += 1
        if added_count > 0:
            self.update_count()
            messagebox.showinfo("Files Added", f"{added_count} file(s) added.")

    def convert_to_pdf(self):
        if len(self.image_paths) == 0:
            messagebox.showwarning("Warning", "Please add at least one image.")
            return

        images = []
        for path in self.image_paths:
            img = Image.open(path).convert("RGB")
            images.append(img)

        save_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            title="Save PDF As"
        )

        if save_path:
            images[0].save(save_path, save_all=True, append_images=images[1:])
            messagebox.showinfo("Success", f"PDF saved as {save_path}")
            self.root.destroy()  # Close window after success

if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = ImageToPDFConverter(root)
    root.mainloop()
'''