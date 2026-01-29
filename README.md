# AI Mail Analyzer

Gemini AI (LLM) kullanarak gelen e-postaları analiz eden ve güvenli/zararlı olarak sınıflandıran bir Python otomasyon projesidir.

## 🚀 Öne Çıkan Özellikler
- **AI-Powered:** Gemini 2.5 Flash modeli ile içerik analizi.
- **Security:** `.env` entegrasyonu ile API anahtarı izolasyonu.
- **Robustness:** Hatalara karşı Retry mekanizması ve kapsamlı loglama (`app.log`).
- **Performance:** Batch processing ile yüksek hızda CSV çıktısı.

## 🛠️ Kurulum

1. Bağımlılıkları yükleyin:
   ```bash
   pip install -r requirements.txt
