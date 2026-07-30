## ENGLISH

# 🎬 Subslate.ai

**Subslate.ai** is a fully automated, local (offline), high-performance AI subtitle translation and speech transcription tool for your movies and TV series.

Without requiring capital investment or cloud API fees, it runs the NLLB-200 machine translation engine and Faster-Whisper speech recognition technology entirely on your own computer.

---

## ✨ Key Features

* **🚀 Smart Bidirectional Translation:** Automatically detects Turkish, English, Russian, and other subtitles in your media folders, then translates them into two different target languages simultaneously.
* **🧠 Local NLLB-200 AI Engine:** Thanks to CTranslate2 hardware acceleration, subtitles are translated within seconds without requiring external software such as Ollama.
* **🎙️ Faster-Whisper (VAD Enabled):** Automatically scans videos without subtitles, detects speech, and generates accurately timed subtitles using VAD (Voice Activity Detection).
* **🎞️ FFmpeg Embedded Subtitle Extraction:** Automatically detects subtitle streams embedded inside video files and extracts them as external `.srt` files.
* **⚡ Power Failure Protection (Resume):** Keeps track of interrupted or incomplete jobs and resumes processing from the exact line where it left off with a single click.
* **📦 No External Dependencies:** No Python or FFmpeg knowledge is required; everything can be installed automatically with a single click.

---

## 🛠️ Installation (One Click)

1. Download this repository as a ZIP archive and extract it to a folder.
2. Double-click the **`kurulum.bat`** file inside the folder.
   *(Even if Python or FFmpeg is not installed on your system, the script will automatically download and install everything.)*
3. Once the installation is complete, launch the application using **`baslat.bat`**.

---

## 💻 Included Models

You can choose between three different NLLB-200 model sizes through the interface based on your system's hardware capabilities:

| Model             | Size    | Speed              | Recommended Use                                |
| ----------------- | ------- | ------------------ | ---------------------------------------------- |
| **NLLB-200 600M** | ~1.2 GB | ⚡ Fastest          | Standard computers and fast translations       |
| **NLLB-200 1.3B** | ~2.4 GB | ⚖️ Balanced        | Better idiom handling and overall performance  |
| **NLLB-200 3.3B** | ~6.5 GB | 🎯 Highest Quality | Powerful GPU systems and literary translations |

---

## 📜 License

This project is open source and distributed under the **MIT License**. It is free to use for film associations, independent filmmakers, and individual users.



## TÜRKÇE

# 🎬 Subslate.ai

**Subslate.ai**, filmleriniz ve dizileriniz için tam otomatik, yerel (offline) çalışan yüksek performanslı bir AI altyazı çeviri ve ses transkripsiyon aracıdır.

Sermaye veya bulut API ücretlerine ihtiyaç duymadan; NLLB-200 makine çeviri motorunu ve Faster-Whisper ses tanıma teknolojisini bilgisayarınızda yerel olarak çalıştırır.

---

## ✨ Öne Çıkan Özellikler

* **🚀 Çift Yönlü Akıllı Çeviri:** Medya klasörlerinizdeki Türkçe/İngilizce/Rusça vb. altyazıları otomatik algılar ve seçtiğiniz 2 farklı hedef dile aynı anda çevirir.
* **🧠 Yerel NLLB-200 AI Motoru:** CTranslate2 donanım ivmesi sayesinde Ollama vb. harici yazılımlara ihtiyaç duymadan saniyeler içinde altyazı çevirir.
* **🎙️ Faster-Whisper (VAD Destekli):** Altyazısı bulunmayan videoların sesini otomatik olarak tarar, konuşmaları VAD (Sessizlik Filtresi) ile tam zamanında altyazıya dönüştürür.
* **🎞️ FFmpeg Gömülü Altyazı Ayıklama:** Videoların içine gömülmüş altyazı akışlarını otomatik olarak tespit eder ve harici `.srt` dosyası olarak çıkarır.
* **⚡ Elektrik Kesintisi Koruması (Resume):** Yarıda kalan veya kesilen işlemleri hafızasında tutar, tek tıkla tam kaldığı satırdan devam eder.
* **📦 Harici Bağımlılıksız:** Python veya FFmpeg bilgisi gerektirmez; tek tıkla tam otomatik kurulum imkanı sunar.

---

## 🛠️ Kurulum (Tek Tıkla)

1. Bu depoyu ZIP olarak indirin ve bir klasöre çıkarın.
2. Klasör içindeki **`kurulum.bat`** dosyasına çift tıklayın.
   *(Sisteminizde Python veya FFmpeg yüklü olmasa bile betik her şeyi otomatik indirip kuracaktır).*
3. Kurulum tamamlandıktan sonra **`baslat.bat`** dosyası ile uygulamayı çalıştırın.

---

## 💻 Kullanılan Modeller

Arayüz üzerinden sisteminizin donanım gücüne göre 3 farklı NLLB-200 model boyutu seçebilirsiniz:

| Model | Boyut | Hız | Kullanım Senaryosu |
|---|---|---|---|
| **NLLB-200 600M** | ~1.2 GB | ⚡ En Hızlı | Standart bilgisayarlar ve hızlı çeviriler |
| **NLLB-200 1.3B** | ~2.4 GB | ⚖️ Dengeli | Yüksek deyim başarısı ve performans |
| **NLLB-200 3.3B** | ~6.5 GB | 🎯 En Yüksek Kalite | Güçlü GPU sistemleri ve edebi çeviriler |

---

## 📜 Lisans

Bu proje açık kaynaklıdır ve **MIT Lisansı** altında dağıtılmaktadır. Sinema dernekleri, bağımsız film yapımcıları ve bireysel kullanıcılar tarafından ücretsiz olarak kullanılabilir.