# Mail analiz programı

import logging
from logging.handlers import RotatingFileHandler
import sys
from utils import load_test_emails, get_api_key, save_results_to_csv
from analyzer import analyze_email

# Geliştirilmiş logging yapılandırması
def setup_logging():
    # Log dosyasını ayarla
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    
    # Dosya log'u
    file_handler = RotatingFileHandler('app.log', maxBytes=5*1024*1024, backupCount=5)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    
    # Console log'u
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()

def main():
    """Ana fonksiyon"""
    logger.info("=== Sistem Başlatıldı ===")
    
    try:
        # 1. API anahtarını kontrol et (hata varsa burda durur)
        api_key = get_api_key()
        
        # 2. Email'leri yükle (yapı kontrol ile)
        emails = load_test_emails()
        
        if not emails:
            logger.warning("Hiç email bulunamadı!")
            print("Uyarı: test_emails.json dosyası boş")
            return
        
        print(f"\n📧 {len(emails)} email bulundu\n")
        logger.info(f"Email yükleme başarılı: {len(emails)} email")
        
        # 3. Her emaili analiz et
        results = []
        failed_count = 0
        
        for idx, email in enumerate(emails, 1):
            print(f"[{idx}/{len(emails)}] İşleniyor: {email['sender']}")
            
            try:
                # AI analizi yap
                analysis = analyze_email(
                    api_key=api_key,
                    email_body=email['body'],
                    sender=email['sender'],
                    max_retries=3
                )
                
                # Sonucu kayıt etmek üzere hazırla
                result = {
                    "id": email['id'],
                    "sender": email['sender'],
                    "subject": email.get('subject', 'Konu Yok'),
                    "status": analysis.get('status', 'HATA'),
                    "reason": analysis.get('reason', 'Bilinmiyor').replace('\n', ' ')[:200]
                }
                results.append(result)
                
                # Çıktı
                status_emoji = "🚨" if analysis['status'] == "SPAM" else "✅"
                print(f"  {status_emoji} {analysis['status']}: {result['reason']}\n")
                
            except Exception as e:
                logger.error(f"Email #{email['id']} analiz hatası: {str(e)}")
                failed_count += 1
                # Başarısız email'i de sonuca ekle
                results.append({
                    "id": email['id'],
                    "sender": email['sender'],
                    "subject": email.get('subject', 'Konu Yok'),
                    "status": "HATA",
                    "reason": f"Analiz başarısız: {str(e)[:100]}"
                })
                print(f"  ⚠️  Analiz başarısız\n")
        
        # 4. Sonuçları CSV'ye TOPLU olarak yaz (verimlilik)
        try:
            save_results_to_csv(results)
            print("\n✅ Tüm sonuçlar 'results.csv' dosyasına kaydedildi")
            logger.info(f"İşlem tamamlandı: {len(results)-failed_count} başarılı, {failed_count} başarısız")
        except Exception as e:
            logger.critical(f"CSV yazma hatası: {str(e)}")
            print(f"\n❌ Hata: Sonuçlar CSV'ye yazılamadı!")
            raise
        
        print("\n=== İşlem Tamamlandı ===\n")
    
    except ValueError as e:
        logger.critical(f"Başlatma hatası: {str(e)}")
        print(f"\n❌ HATA: {str(e)}\n")
        sys.exit(1)
    except FileNotFoundError as e:
        logger.critical(f"Dosya bulunamadı: {str(e)}")
        print(f"\n❌ HATA: {str(e)}\n")
        sys.exit(1)
    except Exception as e:
        logger.critical(f"Beklenmeyen hata: {str(e)}")
        print(f"\n❌ Beklenmeyen hata: {str(e)}\n")
        sys.exit(1)

if __name__ == "__main__":
    main()