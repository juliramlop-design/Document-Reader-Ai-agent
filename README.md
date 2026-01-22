# 🦅 DocRAI – Visual Memory & Screenshot Intelligence

DocRAI is a desktop AI application designed to analyze folders of screenshots, extract text (OCR), generate visual descriptions, and allow semantic search using natural language queries.

It helps users quickly find relevant screenshots such as error messages, UI states, dialogs, or visual elements — even when filenames are forgotten.

---

## 🚀 Key Features

- 📂 Load and process entire folders of screenshots  
- 🧾 Extract text from images using OCR  
- 🖼️ Generate AI-powered image descriptions  
- 🔍 Search images using natural language queries  
- 📊 Rank results with confidence scores  
- 🖥️ Desktop GUI application (Windows)  
- 📦 Distributed as a standalone `.exe` (no Python required)  

---

## 🧠 How It Works

1. **Folder ingestion**
   - User selects a folder containing screenshots

2. **Image processing**
   - Each image is analyzed with:
     - OCR for text extraction
     - Vision-language model for visual understanding

3. **Semantic embedding**
   - OCR text and image description are merged
   - A semantic embedding is generated per image

4. **Search & retrieval**
   - User enters a natural language query
   - Query is embedded and compared to stored embeddings
   - Top matches are returned with similarity scores

---

## 🛠️ Technologies Used

### Artificial Intelligence
- **BLIP (Vision-Language Model)** – image captioning  
- **EasyOCR** – optical character recognition  
- **Sentence Transformers** – semantic embeddings  
- **PyTorch** – model inference backend  

### Application
- **Python 3.11**
- **Tkinter** (GUI)
- **Pillow (PIL)** – image handling
- **NumPy**

### Distribution
- **PyInstaller** – standalone executable packaging  

---

## 📂 Project Structure

