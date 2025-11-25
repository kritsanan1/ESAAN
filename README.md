# 🎵 Isan Traditional Music MIR Dataset
# ชุดข้อมูล MIR ดนตรีอีสานพื้นบ้าน (พิณและแคน)

<p align="center">
  <strong>High-Quality Music Information Retrieval Dataset for Phin (พิณอีสาน) and Khaen (แคน)</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Dataset-5000%2B%20Clips-brightgreen" alt="Dataset Size">
  <img src="https://img.shields.io/badge/License-CC--BY--SA--4.0-blue" alt="License">
  <img src="https://img.shields.io/badge/Audio-22.05kHz%2016bit%20Mono-orange" alt="Audio Format">
  <img src="https://img.shields.io/badge/Pipeline-Apache%20Airflow-red" alt="Pipeline">
</p>

---

## 📋 Table of Contents / สารบัญ

- [English Documentation](#english-documentation)
  - [Project Overview](#project-overview)
  - [Dataset Specifications](#dataset-specifications)
  - [Quick Start](#quick-start)
  - [Project Structure](#project-structure)
- [เอกสารภาษาไทย](#เอกสารภาษาไทย)
  - [ภาพรวมโปรเจกต์](#ภาพรวมโปรเจกต์)
  - [คุณสมบัติชุดข้อมูล](#คุณสมบัติชุดข้อมูล)
  - [เริ่มต้นใช้งาน](#เริ่มต้นใช้งาน)
  - [โครงสร้างโปรเจกต์](#โครงสร้างโปรเจกต์)

---

# English Documentation

## Project Overview

This project creates a **world-class Music Information Retrieval (MIR) dataset** for traditional Isan music, specifically focusing on two primary instruments:

### Target Instruments
- **Phin (พิณอีสาน)**: 3-stringed plucked lute, the heart of Isan music
- **Khaen (แคน)**: 16-pipe bamboo mouth organ, polyphonic wind instrument
- **Ensemble (วงดนตรี)**: Combined Phin+Khaen performances

### Research Goals
- Enable AI/ML models to understand traditional Thai/Isan musical patterns
- Preserve endangered musical techniques through digital annotation
- Support MIR research on non-Western musical traditions
- Create reproducible MLOps pipeline for music dataset curation

### Key Features
✅ **5,000+ audio clips** (2,500 Phin, 2,000 Khaen, 500 Ensemble)  
✅ **Professional annotations**: onset/offset, pitch, techniques, modes  
✅ **Rich metadata**: performer info, recording context, quality metrics  
✅ **Extracted features**: MFCC-40, Mel-128, Chroma, Spectral Contrast  
✅ **100% reproducible** with Apache Airflow orchestration  
✅ **Open license** (CC-BY-SA-4.0) for global research community

## Dataset Specifications

### Audio Quality
- **Format**: WAV (uncompressed)
- **Sample Rate**: 22,050 Hz
- **Bit Depth**: 16-bit
- **Channels**: Mono
- **Loudness**: -23 LUFS (broadcast standard)
- **SNR**: >30 dB minimum
- **Duration**: 3-60 seconds per clip

### Data Split
- **Training**: 80% (~4,000 clips)
- **Validation**: 10% (~500 clips)
- **Test**: 10% (~500 clips)
- Stratified by instrument type and musical mode

### Annotation Schema
Each clip includes:
- **Temporal**: onset/offset timestamps
- **Pitch**: F0 contours, note transcriptions
- **Technique**: plucking patterns, vibrato, drone, polyphonic voicing
- **Musical Mode**: thang san (ทางซั้น), thang yao (ทางย้าว), lai po sai (ลายโป้ซาย)
- **Dynamics**: loudness variations, accents

## Quick Start

### Prerequisites
```bash
# Python 3.9+
python --version

# Install dependencies
pip install -r requirements.txt

# Install Apache Airflow
pip install apache-airflow==2.7.0
```

### Setup
```bash
# Initialize Airflow database
airflow db init

# Create admin user
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com

# Start Airflow webserver (port 8080)
airflow webserver --port 8080

# Start Airflow scheduler (new terminal)
airflow scheduler
```

### Run Data Pipeline
```bash
# Trigger the main DAG
airflow dags trigger isan_music_dataset_pipeline

# Monitor progress
airflow dags list
airflow tasks list isan_music_dataset_pipeline
```

## Project Structure

```
isan-music-mir-dataset/
│
├── README.md                          # This file (Thai + English)
├── requirements.txt                   # Python dependencies
├── setup.py                          # Package installation
├── config.yaml                       # Dataset configuration
├── .gitignore                        # Git ignore rules
├── LICENSE                           # CC-BY-SA-4.0 license
├── CITATION.bib                      # Citation information
│
├── data/                             # Audio data (gitignored, use DVC)
│   ├── raw/                          # Original recordings
│   │   ├── phin/                     # Phin recordings
│   │   ├── khaen/                    # Khaen recordings
│   │   └── ensemble/                 # Combined performances
│   ├── processed/                    # Normalized audio (22.05kHz, mono, -23 LUFS)
│   ├── augmented/                    # Augmented clips
│   ├── features/                     # Extracted features (MFCC, Mel, etc.)
│   └── splits/                       # Train/val/test splits
│       ├── train/
│       ├── val/
│       └── test/
│
├── metadata/                         # CSV metadata files
│   ├── metadata.csv                  # Main metadata (file_id, instrument, duration, etc.)
│   ├── performers.csv                # Performer information
│   ├── recording_sessions.csv        # Recording session logs
│   └── quality_metrics.csv           # Audio quality scores
│
├── annotations/                      # JSON annotation files
│   ├── annotations.json              # Main annotations (onset/offset, pitch, technique)
│   ├── modes.json                    # Musical mode labels
│   └── techniques.json               # Technique taxonomy
│
├── dags/                             # Apache Airflow DAGs
│   ├── isan_music_dataset_pipeline.py    # Main pipeline DAG
│   ├── download_dag.py               # Download & ingestion
│   ├── processing_dag.py             # Validation & normalization
│   ├── feature_extraction_dag.py     # Feature extraction
│   └── annotation_dag.py             # Annotation workflow
│
├── scripts/                          # Data processing scripts
│   ├── download/
│   │   ├── youtube_downloader.py     # YouTube download (legal CC content)
│   │   └── facebook_downloader.py    # Facebook download
│   ├── validation/
│   │   ├── audio_validator.py        # Check duration, silence, corruption
│   │   └── quality_checker.py        # SNR, clipping detection
│   ├── normalization/
│   │   ├── audio_normalizer.py       # Resample to 22.05kHz, mono, -23 LUFS
│   │   └── silence_trimmer.py        # Trim leading/trailing silence
│   ├── feature_extraction/
│   │   ├── extract_mfcc.py           # MFCC-40 extraction
│   │   ├── extract_mel.py            # Mel-spectrogram 128 bins
│   │   ├── extract_chroma.py         # Chroma features
│   │   └── extract_spectral.py       # Spectral contrast
│   ├── augmentation/
│   │   ├── pitch_shift.py            # ±2 semitones
│   │   ├── time_stretch.py           # 0.8-1.2x speed
│   │   └── add_noise.py              # Isan ambient noise
│   └── annotation/
│       ├── onset_detector.py         # Onset/offset detection
│       └── pitch_tracker.py          # F0 tracking
│
├── models/                           # ML models
│   ├── baseline/
│   │   ├── resnet18_classifier.py    # ResNet18 baseline model
│   │   ├── train.py                  # Training script
│   │   └── evaluate.py               # Evaluation script
│   └── checkpoints/                  # Model checkpoints
│
├── notebooks/                        # Jupyter notebooks
│   ├── 01_data_exploration.ipynb     # EDA
│   ├── 02_annotation_analysis.ipynb  # Annotation statistics
│   ├── 03_baseline_training.ipynb    # Train baseline model
│   └── 04_usage_examples.ipynb       # Dataset usage examples
│
├── docs/                             # Documentation
│   ├── data_collection_plan.md       # Data collection strategy
│   ├── recording_guidelines.md       # Recording guide (Thai)
│   ├── annotation_guidelines.md      # Annotation protocol
│   ├── augmentation_plan.md          # Augmentation techniques
│   ├── quality_metrics.md            # Quality assurance
│   ├── budget_timeline.md            # Budget & 90-day timeline
│   └── release_plan.md               # Publication strategy
│
├── tests/                            # Unit tests
│   ├── test_validation.py
│   ├── test_normalization.py
│   └── test_feature_extraction.py
│
└── logs/                             # Airflow logs
```

---

# เอกสารภาษาไทย

## ภาพรวมโปรเจกต์

โปรเจกต์นี้สร้าง **ชุดข้อมูล Music Information Retrieval (MIR) คุณภาพระดับโลก** สำหรับดนตรีอีสานพื้นบ้าน โดยเน้นเครื่องดนตรี 2 ชนิดหลัก:

### เครื่องดนตรีเป้าหมาย
- **พิณอีสาน**: เครื่องดนตรีประเภทดีด 3 สาย หัวใจของดนตรีอีสาน
- **แคน**: เครื่องเป่าไม้ไผ่ 16 ท่อ สามารถเล่นเสียงประสานได้
- **วงดนตรี**: การบรรเลงพิณและแคนร่วมกัน

### เป้าหมายการวิจัย
- ให้โมเดล AI/ML เข้าใจรูปแบบดนตรีอีสานพื้นบ้าน
- อนุรักษ์เทคนิคการบรรเลงที่ใกล้สูญหายผ่านการบันทึกดิจิทัล
- สนับสนุนงานวิจัย MIR สำหรับดนตรีนอกตะวันตก
- สร้าง MLOps pipeline ที่ทำซ้ำได้ 100% สำหรับการจัดการชุดข้อมูลดนตรี

### จุดเด่น
✅ **5,000+ คลิปเสียง** (พิณ 2,500, แคน 2,000, วงดนตรี 500)  
✅ **บันทึกข้อมูลครบถ้วน**: จุดเริ่ม/จบ, ระดับเสียง, เทคนิค, โหมดดนตรี  
✅ **Metadata ละเอียด**: ข้อมูลนักดนตรี, บริบทการบันทึก, คะแนนคุณภาพ  
✅ **Features สำเร็จรูป**: MFCC-40, Mel-128, Chroma, Spectral Contrast  
✅ **ทำซ้ำได้ 100%** ด้วย Apache Airflow  
✅ **License เปิด** (CC-BY-SA-4.0) สำหรับนักวิจัยทั่วโลก

## คุณสมบัติชุดข้อมูล

### คุณภาพเสียง
- **รูปแบบ**: WAV (ไม่บีบอัด)
- **Sample Rate**: 22,050 Hz
- **Bit Depth**: 16-bit
- **Channels**: Mono (เสียงเดี่ยว)
- **Loudness**: -23 LUFS (มาตรฐานออกอากาศ)
- **SNR**: >30 dB ขั้นต่ำ
- **ความยาว**: 3-60 วินาทีต่อคลิป

### การแบ่งข้อมูล
- **Training**: 80% (~4,000 คลิป)
- **Validation**: 10% (~500 คลิป)
- **Test**: 10% (~500 คลิป)
- แบ่งแบบ stratified ตามชนิดเครื่องดนตรีและโหมดดนตรี

### โครงสร้าง Annotation
แต่ละคลิปมี:
- **เวลา**: จุดเริ่มต้น/สิ้นสุด (onset/offset)
- **ระดับเสียง**: F0 contours, โน้ตดนตรี
- **เทคนิค**: รูปแบบการดีด, vibrato, เสียงต่อเนื่อง (drone), polyphonic
- **โหมดดนตรี**: ทางซั้น, ทางย้าว, ลายโป้ซาย
- **Dynamics**: ความดังเบา, จังหวะเน้น

## เริ่มต้นใช้งาน

### ความต้องการของระบบ
```bash
# Python 3.9 ขึ้นไป
python --version

# ติดตั้ง dependencies
pip install -r requirements.txt

# ติดตั้ง Apache Airflow
pip install apache-airflow==2.7.0
```

### การตั้งค่า
```bash
# เริ่มต้น Airflow database
airflow db init

# สร้าง admin user
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com

# เริ่ม Airflow webserver (พอร์ต 8080)
airflow webserver --port 8080

# เริ่ม Airflow scheduler (terminal ใหม่)
airflow scheduler
```

### รัน Data Pipeline
```bash
# เริ่มต้น main DAG
airflow dags trigger isan_music_dataset_pipeline

# ติดตามความคืบหน้า
airflow dags list
airflow tasks list isan_music_dataset_pipeline
```

## โครงสร้างโปรเจกต์

ดูโครงสร้างแบบละเอียดด้านบน (Project Structure) รวมถึง:

- **data/**: ข้อมูลเสียงทั้งหมด (raw, processed, augmented, features, splits)
- **metadata/**: ไฟล์ CSV ข้อมูลเมตา
- **annotations/**: ไฟล์ JSON บันทึกข้อมูล
- **dags/**: Apache Airflow DAGs สำหรับ orchestration
- **scripts/**: สคริปต์ประมวลผลข้อมูล
- **models/**: โมเดล ML (baseline ResNet18)
- **notebooks/**: Jupyter notebooks สำหรับ EDA และตัวอย่างการใช้งาน
- **docs/**: เอกสารประกอบ

---

## 📊 Dataset Statistics (เป้าหมาย)

| Metric | Target |
|--------|--------|
| Total Clips | 5,000+ |
| Phin Clips | 2,500+ |
| Khaen Clips | 2,000+ |
| Ensemble Clips | 500+ |
| Total Duration | ~400-500 hours |
| Unique Performers | 50+ |
| Unique Lais (Patterns) | 100+ |
| Annotated Techniques | 30+ |

## 🎯 Use Cases

1. **Instrument Classification**: Train models to identify Phin vs Khaen
2. **Technique Recognition**: Detect playing techniques (vibrato, drone, etc.)
3. **Mode Classification**: Classify musical modes (thang san, thang yao, etc.)
4. **Pitch Transcription**: Automatic music transcription for Isan music
5. **Music Generation**: Generate new Isan music with AI
6. **Cultural Preservation**: Digital archive of traditional techniques
7. **Education**: Teaching materials for music students

## 📄 License

This dataset is released under **CC-BY-SA-4.0** (Creative Commons Attribution-ShareAlike 4.0 International).

You are free to:
- **Share**: Copy and redistribute the material
- **Adapt**: Remix, transform, and build upon the material

Under the following terms:
- **Attribution**: You must give appropriate credit
- **ShareAlike**: If you remix, transform, or build upon the material, you must distribute your contributions under the same license

## 📚 Citation

If you use this dataset in your research, please cite:

```bibtex
@dataset{isan_music_mir_2025,
  title={Isan Traditional Music MIR Dataset: Phin and Khaen},
  author={[Your Name/Institution]},
  year={2025},
  publisher={Zenodo/HuggingFace},
  doi={[DOI will be generated]},
  url={[GitHub/HuggingFace URL]}
}
```

## 👥 Contributors

- **Project Lead**: [Your Name]
- **Audio Engineers**: [Names]
- **Musicians**: [Names of Phin and Khaen performers]
- **Annotators**: [Names]
- **MLOps**: [Names]

## 🙏 Acknowledgments

Special thanks to:
- Traditional Isan musicians who shared their knowledge
- Music conservationists in Northeastern Thailand
- MIR research community
- [Funding organizations if any]

## 📞 Contact

- **Email**: [your-email@example.com]
- **GitHub**: [github.com/your-repo]
- **HuggingFace**: [huggingface.co/datasets/your-dataset]
- **Website**: [your-website.com]

## 🗺️ Roadmap

- [x] Project setup and planning
- [x] Data collection and organization (Uploaded audio files extracted)
- [x] Audio files organized in proper directory structure
- [x] Spectrograms extracted to features directory
- [x] Project structure implemented according to MIR standards
- [ ] Annotation (Weeks 7-8)
- [ ] Processing and feature extraction (Weeks 9-10)
- [ ] Baseline model training (Weeks 11-12)
- [ ] Dataset release (Week 13)
- [ ] Paper submission (Future work)

---

**Last Updated**: 2025-01-21  
**Version**: 1.0.0-alpha  
**Status**: In Development 🚧
