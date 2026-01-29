# Email analiz modülü

import google.generativeai as genai
import logging
import json
import time
from typing import Dict, Optional

logger = logging.getLogger(__name__)

# Model global olarak tutulur (verimlilik için)
_model_instance = None

def _initialize_model(api_key: str):
    # Model'i bir kez setup et
    global _model_instance
    if _model_instance is None:
        genai.configure(api_key=api_key)
        _model_instance = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("Gemini modeli yapılandırıldı")
    return _model_instance

def analyze_email(api_key: str, email_body: str, sender: str = "Bilinmiyor", max_retries: int = 3):
    # Email'i AI ile analiz et
    model = _initialize_model(api_key)
    
    prompt = f"""
    Bu email'i analiz et: SPAM mı yoksa güvenli mi?
    Cevabını JSON formatında ver: {{"status": "SPAM" veya "SECURE", "reason": "kısa açıklama"}}
    Sadece JSON yaz, başka birşey değil.
    
    Email: {email_body}
    """
    
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            
            # JSON yanıtı parse et
            try:
                # Yanıt içinden JSON'ı çıkart (Markdown ```json``` bloğunu kaldır)
                response_text = response.text.strip()
                if response_text.startswith("```"):
                    response_text = response_text.split("```")[1]
                    if response_text.startswith("json"):
                        response_text = response_text[4:]
                    response_text = response_text.strip()
                
                result = json.loads(response_text)
                
                # Validasyon
                if "status" not in result or "reason" not in result:
                    raise ValueError("JSON eksik alanlar içeriyor")
                
                logger.info(f"Email ({sender}): {result['status']}")
                return result
            
            except json.JSONDecodeError:
                # JSON parse başarısız, sade metin olarak işle
                logger.warning(f"JSON parse hatası ({sender}), sade metin işleniyor")
                text = response.text.upper()
                status = "SPAM" if "SPAM" in text else "SECURE"
                return {
                    "status": status,
                    "reason": response.text[:100]
                }
        
        except TimeoutError as e:
            logger.warning(f"Zaman aşımı ({sender}), deneme {attempt + 1}/{max_retries}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff: 1s, 2s, 4s
        
        except Exception as e:
            logger.error(f"Analiz hatası ({sender}), deneme {attempt + 1}/{max_retries}: {str(e)}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
    
    # Tüm retryleri başarısız olduysa
    logger.error(f"Email analizi başarısız ({sender}) - {max_retries} denemeden sonra")
    return {
        "status": "HATA",
        "reason": "API bağlantısı başarısız, lütfen logları kontrol edin"
    }