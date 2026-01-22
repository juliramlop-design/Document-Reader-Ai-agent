import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
from pathlib import Path
import sys
from processor import DocumentProcessor

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS  # PyInstaller temp folder
    except Exception:
        base_path = Path(__file__).parent
    return Path(base_path) / relative_path

icon_path = resource_path("assets/falcon.ico")

class DocumentApp:
    def __init__(self):
        self.processor = DocumentProcessor()
        self.folder_path: Path | None = None
        self.results = []

        self.root = tk.Tk()
        self.root.title("Document Reader AI")
        self.root.geometry("1150x850")
        self.root.resizable(0, 0)
        self.root.iconbitmap(icon_path)
        self.apply_dark_theme()

        self.setup_ui()
        style = ttk.Style()
        style.theme_use("clam")
        

        style.configure("TFrame", background="#4A4A4A")
        style.configure("TLabel", background="#0f172a", foreground="#000000")
        style.configure("TLabelFrame", background="#6E6E6E", foreground="#ffffff")
        style.configure("TButton",
                        background="#8800E6",
                        foreground="white",
                        padding=6)

        style.map("TButton",
                background=[("active", "#2563eb")])

    # ---------------- UI ----------------
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(btn_frame, text="Select Folder", command=self.load_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Process Folder", command=self.process_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Refresh", command=self.refresh_display).pack(side=tk.LEFT, padx=5)
        
        self.progress = ttk.Progressbar(
            main_frame,
            orient="horizontal",
            mode="determinate",
            length=400
        )
        self.progress.pack(fill=tk.X, pady=6)

        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # LEFT
        list_frame = ttk.LabelFrame(content_frame, text="Your Photos", padding="5")
        list_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        self.file_list = tk.Listbox(list_frame, width=30)
        self.file_list.configure(
            bg="#303030",
            fg="#ffffff",
            font=("Consolas", 10),
            selectbackground="#2563eb",
            selectforeground="#303030",
            relief="flat",
            borderwidth=0
        )
        self.file_list.pack(fill=tk.BOTH, expand=True)
        self.file_list.bind("<<ListboxSelect>>", self.on_file_select)

        # RIGHT
        right_frame = ttk.Frame(content_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # -------- SEARCH BAR (TOP RIGHT) --------
        search_frame = ttk.LabelFrame(right_frame, text="Search", padding="5")
        search_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 8))

        self.search_var = tk.StringVar()

        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var
        )
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        ttk.Button(
            search_frame,
            text="Search",
            command=self.search_images
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            search_frame,
            text="Clear",
            command=self.clear_search
        ).pack(side=tk.LEFT, padx=5)

        # ENTER para buscar
        search_entry.bind("<Return>", lambda e: self.search_images())

        img_frame = ttk.LabelFrame(right_frame, text="Preview", padding="5")
        img_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        self.image_label = ttk.Label(img_frame)
        self.image_label.configure(
            background="#020617"
        )
        self.image_label.pack(fill=tk.BOTH, expand=True)

        text_frame = ttk.LabelFrame(right_frame, text="Extracted Information", padding="5")
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.text_display = tk.Text(text_frame, wrap=tk.WORD)
        self.text_display.configure(
            bg="#020617",
            fg="#ffffff",
            insertbackground="#4A4A4A",
            selectbackground="#2563eb",
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10)
        )
        self.text_display.pack(fill=tk.BOTH, expand=True)
        
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(
            self.root,
            textvariable=self.status_var,
            style="Status.TLabel",
            anchor=tk.W
        ).pack(fill=tk.X)
        
    def apply_dark_theme(self):
        style = ttk.Style(self.root)
        style.theme_use("default")

        # Colores
        BG_MAIN = "#4A4A4A"
        BG_PANEL = "#4A4A4A"
        BG_INPUT = "#4A4A4A"
        ACCENT = "#2563eb"
        TEXT = "#ffffff"

        self.root.configure(bg=BG_MAIN)

        # Frames
        style.configure(
            "TFrame",
            background=BG_MAIN
        )

        style.configure(
            "TLabelframe",
            background=BG_PANEL,
            foreground=TEXT,
            bordercolor="#1e293b",
            relief="flat"
        )

        style.configure(
            "TLabelframe.Label",
            background=BG_PANEL,
            foreground=TEXT,
            font=("Segoe UI", 10, "bold")
        )

        # Buttons
        style.configure(
            "TButton",
            background=ACCENT,
            foreground=TEXT,
            font=("Segoe UI", 10, "bold"),
            padding=8,
            borderwidth=0
        )

        style.map(
            "TButton",
            background=[("active", "#1d4ed8")]
        )

        # Entry
        style.configure(
            "TEntry",
            fieldbackground=BG_INPUT,
            background=BG_INPUT,
            foreground=TEXT,
            insertcolor=TEXT,
            borderwidth=1,
            relief="flat"
        )

        # Status bar
        style.configure(
            "Status.TLabel",
            background=BG_PANEL,
            foreground=TEXT,
            padding=6
        )
        
            
        # ---------------- ACTIONS ----------------
    def load_folder(self):
        folder = filedialog.askdirectory()
        if not folder:
            return

        self.folder_path = Path(folder)
        self.results = []

        self.file_list.delete(0, tk.END)
        self.image_label.configure(image="")
        self.text_display.delete(1.0, tk.END)

        image_extensions = {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}

        for file in sorted(self.folder_path.iterdir()):
            if file.suffix.lower() in image_extensions:
                self.file_list.insert(tk.END, file.name)

        self.status_var.set(f"Folder loaded: {self.folder_path.name}")


    def process_folder(self):
        if not self.folder_path:
            messagebox.showwarning("Warning", "Please select a folder first")
            return

        self.progress["value"] = 0

        def update_progress(current, total):
            self.progress["maximum"] = total
            self.progress["value"] = current
            self.status_var.set(f"Processing image {current}/{total}")
            self.root.update_idletasks()

        try:
            self.status_var.set("Processing folder...")
            self.results = self.processor.process_folder(
                self.folder_path,
                progress_callback=update_progress
            )

            self.file_list.delete(0, tk.END)
            for result in self.results:
                self.file_list.insert(tk.END, Path(result["file"]).name)

        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.progress["value"] = 0
            self.status_var.set("Ready")


    def refresh_display(self):
        self.folder_path = None
        self.results = []

        self.file_list.delete(0, tk.END)
        self.image_label.configure(image="")
        self.text_display.delete(1.0, tk.END)

        self.status_var.set("Ready")

    # ---------------- SELECTION ----------------
    def on_file_select(self, event):
        if not self.file_list.curselection():
            return

        index = self.file_list.curselection()[0]

        data_source = (
            self.search_results
            if hasattr(self, "search_results") and self.search_results
            else self.results
        )

        if index >= len(data_source):
            return

        result = data_source[index]
        file_path = Path(result["file"])

        # IMAGE
        try:
            img = Image.open(file_path)
            img.thumbnail((400, 400))
            photo = ImageTk.PhotoImage(img)
            self.image_label.configure(image=photo)
            self.image_label.image = photo
        except Exception as e:
            self.image_label.configure(image="")
            self.text_display.insert(tk.END, f"\n[Error loading image: {e}]")

        # TEXT
        self.text_display.delete(1.0, tk.END)

        if result.get("type") == "error":
            self.text_display.insert(
                tk.END,
                f"❌ ERROR\n{result.get('error', 'Unknown error')}"
            )
            return

        self.text_display.insert(tk.END, "🧾 EXTRACTED TEXT (OCR)\n")
        self.text_display.insert(tk.END, "-" * 40 + "\n")
        self.text_display.insert(
            tk.END,
            (result.get("text") or "No text detected.") + "\n\n"
        )

        self.text_display.insert(tk.END, "🖼️ IMAGE DESCRIPTION\n")
        self.text_display.insert(tk.END, "-" * 40 + "\n")
        self.text_display.insert(
            tk.END,
            result.get("description", "No description available.")
        )
    #---------Search Resould------------        
    def search_images(self):
        query = self.search_var.get().strip()
        if not query:
            messagebox.showwarning("Empty query", "Please enter a search query")
            return

        if not self.results:
            messagebox.showwarning("No data", "Process a folder first")
            return

        try:
            matches = self.processor.search(query, self.results)

            self.file_list.delete(0, tk.END)

            self.search_results = matches  # 👈 guardamos resultados filtrados

            for item in matches:
                name = Path(item["file"]).name
                score = f"{item['score']:.2f}"
                self.file_list.insert(tk.END, f"{name}  ({score})")

            if self.file_list.size() > 0:
                self.file_list.selection_set(0)
                self.file_list.event_generate("<<ListboxSelect>>")

            self.status_var.set(f"Found {len(matches)} results")

        except Exception as e:
            messagebox.showerror("Search error", str(e))
            
    #---Clear Search----        
    def clear_search(self):
        self.search_var.set("")
        self.search_results = None

        self.file_list.delete(0, tk.END)

        if self.folder_path:
            for item in self.results:
                self.file_list.insert(
                    tk.END,
                    Path(item["file"]).name
                )

        self.text_display.delete(1.0, tk.END)
        self.image_label.configure(image='')
        self.status_var.set("Search cleared")


#---------Main------------
if __name__ == "__main__":
    app = DocumentApp()
    app.root.mainloop()
