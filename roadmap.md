# 🗺️ Isan Traditional Music MIR Dataset - Detailed Implementation Roadmap

## 📋 Current Status Overview

| Phase | Status | Timeline | Progress |
|-------|--------|----------|----------|
| Project Setup | ✅ Complete | Week 1-2 | 100% |
| Data Collection | 🔄 In Progress | Week 3-6 | 15% |
| Annotation | ⏳ Pending | Week 7-8 | 0% |
| Processing & Features | ⏳ Pending | Week 9-10 | 0% |
| Model Training | ⏳ Pending | Week 11-12 | 0% |
| Dataset Release | ⏳ Pending | Week 13 | 0% |

---

## 🔍 Phase 1: Data Collection (Weeks 3-6) - CURRENT FOCUS

### Week 3: Data Sources & Collection Infrastructure
**Status**: 🔄 In Progress | **Target Completion**: January 28, 2025

#### Tasks:
- [ ] Set up recording partnerships with 5+ Isan musicians
- [ ] Configure recording equipment (4-channel setup: main + ambient mics)
- [ ] Create data collection forms and consent documents
- [ ] Set up YouTube/Facebook download infrastructure
- [ ] Implement audio validation pipeline

#### Deliverables:
```bash
# Expected directory structure after Week 3
data/raw/
├── phin/
│   ├── performer_001/
│   │   ├── session_001/
│   │   │   ├── raw_001.wav
│   │   │   └── raw_002.wav
│   └── performer_002/
├── khaen/
│   └── performer_003/
└── ensemble/
    └── group_001/
```

#### Technical Implementation:
```python
# scripts/download/recording_session.py
def record_session(performer_id, instrument_type, session_config):
    """
    Record high-quality audio sessions
    - Sample rate: 96kHz (oversample for processing)
    - Bit depth: 24-bit
    - Channels: 4 (main + ambient)
    """
    pass
```

### Week 4: Field Recording & Quality Control
**Status**: ⏳ Pending | **Target Completion**: February 4, 2025

#### Tasks:
- [ ] Conduct 10+ recording sessions (target: 500 clips)
- [ ] Implement real-time quality monitoring
- [ ] Create backup and redundancy systems
- [ ] Document recording conditions and performer info

#### Quality Metrics:
- Signal-to-Noise Ratio: >30 dB
- Dynamic Range: >40 dB
- Frequency Response: 20Hz-20kHz ±1dB
- Total Harmonic Distortion: <0.1%

### Week 5: Data Ingestion & Pre-processing
**Status**: ⏳ Pending | **Target Completion**: February 11, 2025

#### Tasks:
- [ ] Normalize audio to 22.05kHz, 16-bit, mono
- [ ] Trim silence and normalize loudness to -23 LUFS
- [ ] Validate audio quality and reject corrupted files
- [ ] Generate preliminary metadata

#### Airflow DAG Implementation:
```python
# dags/processing_dag.py
def validate_audio_quality(audio_path):
    """
    Validate audio files for:
    - Duration: 3-60 seconds
    - Clipping: <1% samples at max
    - Silence: <30% of duration
    - Corruption: No decode errors
    """
    pass
```

### Week 6: Data Augmentation & Expansion
**Status**: ⏳ Pending | **Target Completion**: February 18, 2025

#### Tasks:
- [ ] Implement audio augmentation pipeline
- [ ] Create synthetic variations (pitch shift, time stretch)
- [ ] Add ambient Isan background sounds
- [ ] Achieve target: 2,500 clips minimum

---

## ✏️ Phase 2: Annotation (Weeks 7-8)

### Week 7: Annotation Tool Setup & Training
**Status**: ⏳ Pending | **Target Completion**: February 25, 2025

#### Tasks:
- [ ] Deploy annotation interface (likely Audacity + custom plugins)
- [ ] Train 3 annotators on Isan music theory
- [ ] Create annotation guidelines and examples
- [ ] Set up inter-annotator agreement protocols

#### Annotation Schema:
```json
{
  "onset": [0.0, 1.2, 2.4],
  "offset": [1.1, 2.3, 3.5],
  "pitch": {
    "f0_hz": [220.0, 233.1, 246.9],
    "note_name": ["A3", "Bb3", "B3"]
  },
  "technique": {
    "type": "vibrato",
    "intensity": 0.8,
    "rate_hz": 5.5
  },
  "mode": "thang_san",
  "dynamics": {
    "loudness_lufs": -23.0,
    "accent": true
  }
}
```

### Week 8: Annotation Production
**Status**: ⏳ Pending | **Target Completion**: March 4, 2025

#### Tasks:
- [ ] Annotate 1,000+ clips with temporal and pitch information
- [ ] Label musical modes and playing techniques
- [ ] Calculate inter-annotator agreement (target: >85%)
- [ ] Generate annotation statistics and quality reports

---

## ⚙️ Phase 3: Processing & Feature Extraction (Weeks 9-10)

### Week 9: Feature Extraction Pipeline
**Status**: ⏳ Pending | **Target Completion**: March 11, 2025

#### Tasks:
- [ ] Implement MFCC-40 extraction
- [ ] Extract Mel-spectrogram (128 bins)
- [ ] Compute Chroma features
- [ ] Calculate Spectral Contrast

#### Technical Specifications:
```python
# scripts/feature_extraction/extract_mfcc.py
def extract_mfcc(audio_path, n_mfcc=40, hop_length=512):
    """
    Extract MFCC features optimized for Isan music:
    - Sample rate: 22.05kHz
    - Window: 2048 samples (~93ms)
    - Hop: 512 samples (~23ms)
    - 40 MFCC coefficients
    """
    pass
```

### Week 10: Feature Validation & Storage
**Status**: ⏳ Pending | **Target Completion**: March 18, 2025

#### Tasks:
- [ ] Validate extracted features for consistency
- [ ] Store features in efficient format (HDF5/Parquet)
- [ ] Create feature statistics and visualizations
- [ ] Implement feature caching system

---

## 🤖 Phase 4: Baseline Model Training (Weeks 11-12)

### Week 11: Model Architecture & Training
**Status**: ⏳ Pending | **Target Completion**: March 25, 2025

#### Tasks:
- [ ] Implement ResNet18 classifier for instrument recognition
- [ ] Create training pipeline with proper validation
- [ ] Implement data augmentation for training
- [ ] Set up experiment tracking (MLflow/Weights & Biases)

#### Model Architecture:
```python
# models/baseline/resnet18_classifier.py
class IsanInstrumentClassifier(nn.Module):
    def __init__(self, num_classes=3):
        super().__init__()
        self.backbone = torchvision.models.resnet18(pretrained=True)
        self.backbone.conv1 = nn.Conv2d(1, 64, 7, 2, 3)
        self.backbone.fc = nn.Linear(512, num_classes)
    
    def forward(self, x):
        return self.backbone(x)
```

### Week 12: Evaluation & Analysis
**Status**: ⏳ Pending | **Target Completion**: April 1, 2025

#### Tasks:
- [ ] Evaluate model on test set
- [ ] Generate confusion matrix and classification report
- [ ] Analyze model errors and failure cases
- [ ] Create baseline performance benchmarks

#### Expected Performance:
- Instrument Classification: >90% accuracy
- Mode Classification: >80% accuracy
- Technique Recognition: >75% accuracy

---

## 📊 Phase 5: Dataset Release (Week 13)

### Week 13: Release Preparation
**Status**: ⏳ Pending | **Target Completion**: April 8, 2025

#### Tasks:
- [ ] Finalize dataset documentation
- [ ] Create dataset cards for HuggingFace
- [ ] Generate dataset statistics and visualizations
- [ ] Prepare release packages (audio + features + annotations)

#### Release Platforms:
- **Primary**: HuggingFace Datasets
- **Secondary**: Zenodo (permanent DOI)
- **Tertiary**: GitHub (code + docs)

---

## 📝 Phase 6: Paper Submission (Future Work)

### Target Venues:
1. **ISMIR 2025** (International Society for Music Information Retrieval)
2. **IEEE TASLP** (IEEE/ACM Transactions on Audio, Speech, and Language Processing)
3. **Journal of New Music Research**

### Paper Structure:
1. Introduction: Traditional music preservation
2. Related Work: MIR for non-Western music
3. Dataset Design: Collection, annotation, validation
4. Experiments: Baseline models and results
5. Discussion: Impact and future work

---

## 🎯 Success Metrics

### Quantitative Targets:
- **Audio Clips**: 5,000+ (target: 2,500 Phin, 2,000 Khaen, 500 Ensemble)
- **Annotation Coverage**: 100% of clips
- **Audio Quality**: >30 dB SNR for all clips
- **Model Performance**: >90% instrument classification

### Qualitative Targets:
- **Cultural Authenticity**: Verified by Isan music experts
- **Research Impact**: Citations and usage in MIR community
- **Educational Value**: Used in Thai music education
- **Preservation Value**: Documents endangered techniques

---

## 🚨 Risk Assessment & Mitigation

### High-Risk Items:
1. **Musician Recruitment** → Mitigation: Multiple partnerships, fair compensation
2. **Annotation Quality** → Mitigation: Expert training, multiple annotators
3. **Technical Issues** → Mitigation: Backup systems, testing protocols
4. **Timeline Delays** → Mitigation: Parallel workflows, priority features

### Contingency Plans:
- Reduce initial target to 3,000 clips if needed
- Focus on Phin first, add Khaen in follow-up
- Use existing recordings if field recording fails

---

## 📅 Detailed Timeline

| Week | Dates | Phase | Key Deliverables |
|------|-------|-------|------------------|
| 3 | Jan 21-27 | Data Collection | Recording setup, 100 clips |
| 4 | Jan 28-Feb 3 | Data Collection | 500 clips, quality validation |
| 5 | Feb 4-10 | Data Collection | 1,500 clips, processing |
| 6 | Feb 11-17 | Data Collection | 2,500+ clips, augmentation |
| 7 | Feb 18-24 | Annotation | Tool setup, training |
| 8 | Feb 25-Mar 3 | Annotation | 1,000+ annotated clips |
| 9 | Mar 4-10 | Processing | Feature extraction |
| 10 | Mar 11-17 | Processing | Feature validation |
| 11 | Mar 18-24 | Model Training | Baseline model |
| 12 | Mar 25-31 | Model Training | Evaluation, analysis |
| 13 | Apr 1-7 | Release | Dataset publication |

---

## 🔧 Technical Dependencies

### Hardware Requirements:
- Recording Equipment: 4-channel audio interface, professional mics
- Computing: GPU for model training (RTX 3080+ recommended)
- Storage: 2TB+ for raw audio, 500GB for processed data

### Software Requirements:
- Python 3.9+ with scientific stack (numpy, scipy, librosa)
- Apache Airflow 2.7+ for pipeline orchestration
- PyTorch 2.0+ for deep learning
- PostgreSQL for metadata storage

### External Services:
- HuggingFace Hub for dataset hosting
- Zenodo for permanent archiving
- Google Drive/Dropbox for backup storage

---

**Last Updated**: January 21, 2025  
**Next Review**: January 28, 2025  
**Document Owner**: Project Lead