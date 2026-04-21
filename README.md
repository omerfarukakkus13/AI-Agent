# 🤖 SE4458 - AI Holiday Agent

Bu proje, kullanıcıların tatil planlarını yapmalarına yardımcı olan, **Ollama (Llama 3)** tabanlı, akıllı bir chatbot uygulamasıdır. Kullanıcılar şehir araması yapabilir, ilanları listeleyebilir, yorumları okuyabilir ve rezervasyon yapabilirler.

## 🚀 Özellikler

- **Akıllı Karar Mekanizması:** Kullanıcının doğal dil girişlerini analiz ederek hangi aksiyonu (arama, rezervasyon, yorum) alacağını belirler.
- **Gerçek Zamanlı İletişim:** Frontend ve Backend arasındaki iletişim **Firebase Firestore** üzerinden anlık olarak gerçekleşir.
- **Yerel LLM (Ollama):** Veri gizliliği ve performans için yerel Llama 3 modelini kullanır.
- **API Entegrasyonu:** Spring Boot API Gateway üzerinden ilan ve rezervasyon servislerine bağlanır.
- **Hafıza (Memory):** Sohbet geçmişini hatırlayarak bağlama uygun cevaplar verir.

## 🛠️ Teknolojiler

- **Frontend:** React, Firebase SDK
- **Backend:** Python, Firebase Admin SDK
- **Yapay Zeka:** Ollama (Llama 3)
- **Veritabanı:** Google Firebase / Firestore

## 📦 Kurulum

### 1. Backend Kurulumu
```bash
cd agent-backend
# Gerekli kütüphaneleri kurun
pip install firebase-admin ollama requests
# Ollama'nın çalıştığından emin olun
ollama run llama3
# Backend'i başlatın
python main.py
```

### 2. Frontend Kurulumu
```bash
cd frontend
npm install
npm run dev
```

## 🔑 Yapılandırma
- Firebase'e bağlanabilmek için `agent-backend` klasörüne geçerli bir `serviceAccountKey.json` dosyası eklemelisiniz.
- API Gateway'in `http://localhost:8081` adresinde çalıştığından emin olun.

## 📝 Lisans
Bu proje SE4458 dersi kapsamında geliştirilmiştir.
