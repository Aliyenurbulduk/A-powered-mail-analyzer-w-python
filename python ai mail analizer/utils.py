# Yardımcı fonksiyonlar

import json
import os
import csv
import logging
from dotenv import load_dotenv

load_dotenv()

# Logging yapılandırması
logger = logging.getLogger(__name__)

def get_api_key():
    # .env'den API key al
    key = os.getenv("GOOGLE_API_KEY")
    if not key or key == "your_google_api_key_here":
        raise ValueError("API key eksik! .env dosyasını düzenle.")
    return key

def load_test_emails(file_path="test_email.json"):
    # JSON dosyasından email'leri oku
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            emails = json.load(f)
        
        # Gerekli alanları kontrol et
        for email in emails:
            for field in ["id", "sender", "body"]:
                if field not in email:
                    raise ValueError(f"Eksik alan: {field}")
        
        logger.info(f"{len(emails)} email yüklendi")
        return emails
    except Exception as e:
        logger.critical(f"Hata: {str(e)}")
        raise

def save_results_to_csv(results_list, file_path="results.csv"):
    # Sonuçları CSV'ye yaz
    try:
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "sender", "subject", "status", "reason"])
            writer.writeheader()
            writer.writerows(results_list)
        logger.info(f"{len(results_list)} sonuç kaydedildi")
    except Exception as e:
        logger.error(f"Hata: {str(e)}")
        raise
