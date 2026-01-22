from pathlib import Path
from typing import Union
import logging
import torch
from PIL import Image
import easyocr
from transformers import BlipProcessor, BlipForConditionalGeneration
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# -------------------------------------------------
# Logging
# -------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
torch.set_grad_enabled(False)

# -------------------------------------------------
# Document Processor
# -------------------------------------------------
class DocumentProcessor:
    def __init__(self, ocr_lang: str = "es"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Using device: {self.device}")

        # OCR
        self.reader = easyocr.Reader([ocr_lang], gpu=self.device == "cuda")

        # Image Captioning (BLIP)
        model_name = "Salesforce/blip-image-captioning-base"
        self.device = "cpu"
        self.embedder = SentenceTransformer(
            "all-MiniLM-L6-v2",
            device=self.device
        )
        self.caption_processor = BlipProcessor.from_pretrained(model_name)
        self.caption_model = BlipForConditionalGeneration.from_pretrained(model_name)
        self.caption_model.to(self.device)
        self.caption_model.eval()

    # -------------------------------------------------
    # OCR
    # -------------------------------------------------
    def extract_text(self, image_path):
        try:
            result = self.reader.readtext(
                str(image_path),
                detail=1,
                paragraph=False
            )

            if not result:
                return ""

            texts = [item[1] for item in result]
            text = "\n".join(texts)

            return text.strip()

        except Exception as e:
            logger.error(f"OCR error: {e}")
            return ""

    # -------------------------------------------------
    # IMAGE DESCRIPTION (BLIP)
    # -------------------------------------------------
    def describe_image(self, image_path: Union[str, Path]) -> str:
        try:
            image = Image.open(image_path).convert("RGB")

            inputs = self.caption_processor(
                images=image,
                return_tensors="pt"
            ).to(self.device)

            with torch.no_grad():
                output = self.caption_model.generate(
                    **inputs,
                    max_length=50
                )

            return self.caption_processor.decode(
                output[0],
                skip_special_tokens=True
            )

        except Exception as e:
            logger.error(f"Caption error: {e}")
            return "Could not generate image description."
        
    def build_embedding(self, text: str, description: str):
        combined = f"{text}\n{description}".strip()
        return self.embedder.encode(combined, normalize_embeddings=True)
    
    # -------------------------------------------------
    # SINGLE IMAGE
    # -------------------------------------------------
    def process_image(self, image_path: Path):
        text = self.extract_text(image_path)
        description = self.describe_image(image_path)

        embedding = self.build_embedding(text, description)

        return {
            "file": str(image_path),
            "text": text,
            "description": description,
            "embedding": embedding
        }


    # -------------------------------------------------
    # FOLDER
    # -------------------------------------------------
    def process_folder(self, folder_path: Path, progress_callback=None):
        results = []

        image_paths = [
            p for p in folder_path.iterdir()
            if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}
        ]

        total = len(image_paths)

        for i, image_path in enumerate(image_paths, start=1):
            try:
                # OCR
                text = self.extract_text(image_path)

                # IMAGE DESCRIPTION (BLIP)
                description = self.describe_image(image_path)

                # EMBEDDING
                full_text = f"{text} {description}".strip()
                embedding = self.embedder.encode(full_text)

                results.append({
                    "file": str(image_path.resolve()),
                    "text": text,
                    "description": description,
                    "embedding": embedding,
                    "type": "image"
                })

            except Exception as e:
                results.append({
                    "file": str(image_path.resolve()),
                    "type": "error",
                    "error": str(e)
                })

            # 🔵 PROGRESS CALLBACK
            if progress_callback:
                progress_callback(i, total)

        return results

    
    # -------------------------------------------------
    # Search 
    # -------------------------------------------------

    def search(self, query: str, results: list, top_k: int = 5):
        query_embedding = self.embedder.encode(
            query,
            normalize_embeddings=True
        )

        scored = []
        for item in results:
            score = cosine_similarity(
                [query_embedding],
                [item["embedding"]]
            )[0][0]

            scored.append({
                "file": item["file"],
                "score": float(score),
                "text": item["text"],
                "description": item["description"]
                })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]

