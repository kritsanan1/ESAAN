# Metadata Schema Documentation
# เอกสารโครงสร้าง Metadata สำหรับ Isan Music MIR Dataset

## Overview / ภาพรวม

This document defines the complete metadata schema for the Isan Traditional Music MIR Dataset. The schema is designed to capture all relevant information for Music Information Retrieval research while preserving cultural and musicological context.

เอกสารนี้กำหนดโครงสร้าง metadata แบบสมบูรณ์สำหรับชุดข้อมูล MIR ดนตรีอีสาน Schema ออกแบบเพื่อบันทึกข้อมูลที่เกี่ยวข้องทั้งหมดสำหรับงานวิจัย MIR พร้อมทั้งอนุรักษ์บริบททางวัฒนธรรมและดนตรีศาสตร์

## Files Structure / โครงสร้างไฟล์

```
metadata/
├── metadata.csv              # Main metadata file (primary dataset metadata)
├── performers.csv            # Performer information database
├── recording_sessions.csv    # Recording session logs
├── quality_metrics.csv       # Audio quality assessment scores
├── instruments_catalog.csv   # Catalog of physical instruments used
└── metadata_schema.md        # This documentation file
```

---

## 1. Main Metadata File (metadata.csv)

### Schema Definition

| Field Name | Type | Required | Description (EN) | คำอธิบาย (TH) |
|------------|------|----------|------------------|---------------|
| `file_id` | String | Yes | Unique identifier (format: `INST_YYYYMMDD_SEQNUM`) | รหัสไฟล์เฉพาะตัว |
| `file_path` | String | Yes | Relative path to audio file | ที่อยู่ไฟล์เสียง |
| `file_name` | String | Yes | Original filename | ชื่อไฟล์ต้นฉบับ |
| `instrument` | Enum | Yes | `phin`, `khaen`, `ensemble` | เครื่องดนตรี |
| `duration_seconds` | Float | Yes | Audio duration in seconds | ความยาวเสียง (วินาที) |
| `sample_rate` | Integer | Yes | Sample rate in Hz | อัตราการสุ่มตัวอย่าง |
| `bit_depth` | Integer | Yes | Bit depth (16, 24, 32) | ความละเอียด bit |
| `channels` | Integer | Yes | Number of channels (1=mono, 2=stereo) | จำนวนช่องสัญญาณ |
| `file_size_mb` | Float | Yes | File size in megabytes | ขนาดไฟล์ (MB) |
| `musical_mode` | String | No | Musical mode/scale (e.g., `thang_san`, `thang_yao`) | โหมดดนตรี |
| `lai_pattern` | String | No | Traditional pattern name (e.g., `lai_po_sai`, `lai_soi`) | ชื่อลาย |
| `tempo_bpm` | Float | No | Average tempo in beats per minute | จังหวะเฉลี่ย (BPM) |
| `tempo_category` | Enum | No | `slow`, `medium`, `fast` | ประเภทจังหวะ |
| `key_note` | String | No | Root note/key (e.g., `C`, `D`, `G`) | คีย์หลัก |
| `tuning_system` | String | No | Tuning system description | ระบบการเทียบเสียง |
| `performer_id` | String | Yes | Foreign key to `performers.csv` | รหัสนักดนตรี |
| `performer_name` | String | Yes | Performer's name | ชื่อนักดนตรี |
| `recording_session_id` | String | Yes | Foreign key to `recording_sessions.csv` | รหัส recording session |
| `recording_date` | Date | Yes | Recording date (YYYY-MM-DD) | วันที่บันทึก |
| `recording_time` | Time | No | Recording time (HH:MM:SS) | เวลาที่บันทึก |
| `recording_location` | String | Yes | Location (province, venue) | สถานที่บันทึก |
| `recording_province` | String | Yes | Thai province name | จังหวัด |
| `recording_venue_type` | Enum | No | `studio`, `temple`, `home`, `outdoor`, `concert_hall` | ประเภทสถานที่ |
| `recording_environment` | Enum | Yes | `controlled`, `semi_controlled`, `ambient` | สภาพแวดล้อม |
| `microphone_model` | String | No | Microphone model used | รุ่นไมโครโฟน |
| `audio_interface` | String | No | Audio interface model | Audio interface |
| `recording_engineer` | String | No | Name of recording engineer | ชื่อวิศวกรเสียง |
| `source_type` | Enum | Yes | `field_recording`, `youtube_cc`, `facebook_cc`, `cd_archive`, `public_domain` | แหล่งที่มา |
| `source_url` | String | No | Original source URL (if applicable) | URL ต้นฉบับ |
| `source_license` | String | Yes | License of source material | สิทธิ์การใช้งาน |
| `annotation_status` | Enum | Yes | `unannotated`, `partial`, `complete`, `verified` | สถานะ annotation |
| `annotator_ids` | String | No | Comma-separated annotator IDs | รหัสผู้ annotate |
| `annotation_date` | Date | No | Date of annotation completion | วันที่ annotate เสร็จ |
| `quality_score` | Float | Yes | Overall quality score (0-10) | คะแนนคุณภาพรวม |
| `snr_db` | Float | No | Signal-to-Noise Ratio in dB | อัตราส่วนสัญญาณต่อเสียงรบกวน |
| `thd_percent` | Float | No | Total Harmonic Distortion percentage | % ความผิดเพี้ยนฮาร์โมนิก |
| `clipping_ratio` | Float | No | Ratio of clipped samples (0-1) | สัดส่วนสัญญาณที่ clipping |
| `dynamic_range_db` | Float | No | Dynamic range in dB | ช่วงไดนามิก |
| `loudness_lufs` | Float | No | Integrated loudness (LUFS) | ความดัง (LUFS) |
| `silence_ratio` | Float | No | Ratio of silent segments (0-1) | สัดส่วนช่วงเงียบ |
| `spectral_centroid_hz` | Float | No | Average spectral centroid | จุดศูนย์กลางสเปกตรัมเฉลี่ย |
| `dataset_split` | Enum | Yes | `train`, `val`, `test` | การแบ่งข้อมูล |
| `augmented_from` | String | No | Original file_id if this is augmented | ไฟล์ต้นทางถ้าเป็น augmented |
| `augmentation_types` | String | No | Comma-separated augmentation applied | ประเภท augmentation |
| `cultural_context` | Text | No | Cultural/historical context notes | บริบททางวัฒนธรรม |
| `performance_notes` | Text | No | Notes about the performance | หมายเหตุการบรรเลง |
| `tags` | String | No | Comma-separated tags | แท็ก |
| `verified_by` | String | No | Name of person who verified quality | ผู้ตรวจสอบคุณภาพ |
| `verification_date` | Date | No | Date of quality verification | วันที่ตรวจสอบ |
| `copyright_status` | Enum | Yes | `public_domain`, `cc_by_sa`, `permission_granted` | สถานะลิขสิทธิ์ |
| `created_at` | Datetime | Yes | Timestamp of record creation | วันเวลาที่สร้างระเบียน |
| `updated_at` | Datetime | Yes | Timestamp of last update | วันเวลาที่แก้ไขล่าสุด |

### Example Row

```csv
file_id,file_path,file_name,instrument,duration_seconds,sample_rate,bit_depth,channels,file_size_mb,musical_mode,lai_pattern,tempo_bpm,tempo_category,key_note,performer_id,performer_name,recording_date,recording_location,recording_province,source_type,quality_score,snr_db,dataset_split,copyright_status,created_at
PHIN_20250115_001,data/raw/phin/PHIN_20250115_001.wav,phin_lai_po_sai_01.wav,phin,45.3,22050,16,1,1.89,thang_san,lai_po_sai,120,medium,D,PERF_001,อาจารย์บุญเลิศ แสงทอง,2025-01-15,วัดโนนสว่าง อ.เมือง,ขอนแก่น,field_recording,9.2,34.5,train,permission_granted,2025-01-15T14:30:00Z
```

---

## 2. Performers Database (performers.csv)

### Schema Definition

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `performer_id` | String | Yes | Unique performer ID (format: `PERF_NNN`) |
| `full_name_thai` | String | Yes | Full name in Thai |
| `full_name_english` | String | No | Romanized name |
| `nickname` | String | No | Stage name or nickname |
| `birth_year` | Integer | No | Year of birth |
| `gender` | Enum | No | `male`, `female`, `other`, `prefer_not_to_say` |
| `province_origin` | String | No | Province of origin |
| `primary_instrument` | Enum | Yes | `phin`, `khaen`, `both` |
| `years_experience` | Integer | No | Years of playing experience |
| `skill_level` | Enum | No | `beginner`, `intermediate`, `advanced`, `master` |
| `formal_training` | Boolean | No | Has formal music education |
| `teacher_name` | String | No | Name of primary teacher/mentor |
| `performance_style` | String | No | Style description |
| `awards_achievements` | Text | No | Notable awards or achievements |
| `contact_email` | String | No | Email address |
| `contact_phone` | String | No | Phone number |
| `consent_form_signed` | Boolean | Yes | Consent form signed |
| `consent_date` | Date | No | Date of consent |
| `payment_amount_thb` | Float | No | Payment amount in Thai Baht |
| `payment_date` | Date | No | Date of payment |
| `bio_notes` | Text | No | Biographical notes |
| `photo_path` | String | No | Path to performer photo |
| `created_at` | Datetime | Yes | Record creation timestamp |
| `updated_at` | Datetime | Yes | Last update timestamp |

---

## 3. Recording Sessions (recording_sessions.csv)

### Schema Definition

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `session_id` | String | Yes | Unique session ID (format: `SESSION_YYYYMMDD_NNN`) |
| `session_date` | Date | Yes | Date of recording session |
| `session_start_time` | Time | No | Session start time |
| `session_end_time` | Time | No | Session end time |
| `location_name` | String | Yes | Venue name |
| `location_address` | String | No | Full address |
| `location_province` | String | Yes | Province |
| `location_type` | Enum | No | `studio`, `temple`, `home`, `outdoor`, `other` |
| `room_acoustics` | Text | No | Description of room acoustics |
| `ambient_noise_level` | Enum | No | `silent`, `quiet`, `moderate`, `noisy` |
| `temperature_celsius` | Float | No | Room temperature |
| `humidity_percent` | Float | No | Relative humidity |
| `equipment_setup` | Text | No | Description of equipment setup |
| `microphone_placement` | Text | No | Microphone placement notes |
| `recording_engineer` | String | No | Name of engineer |
| `assistant_names` | String | No | Names of assistants |
| `total_clips_recorded` | Integer | No | Number of clips recorded |
| `total_duration_minutes` | Float | No | Total recording duration |
| `session_notes` | Text | No | General session notes |
| `technical_issues` | Text | No | Any technical problems |
| `created_at` | Datetime | Yes | Record creation |
| `updated_at` | Datetime | Yes | Last update |

---

## 4. Quality Metrics (quality_metrics.csv)

### Schema Definition

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `file_id` | String | Yes | Foreign key to metadata.csv |
| `analysis_date` | Datetime | Yes | Date of quality analysis |
| `analyzer_version` | String | Yes | Version of analysis software |
| `snr_db` | Float | Yes | Signal-to-Noise Ratio |
| `thd_percent` | Float | No | Total Harmonic Distortion |
| `thd_n_percent` | Float | No | THD + Noise |
| `clipping_detected` | Boolean | Yes | Clipping detected flag |
| `clipping_count` | Integer | No | Number of clipped samples |
| `clipping_ratio` | Float | No | Ratio of clipped samples |
| `peak_level_db` | Float | Yes | Peak level in dBFS |
| `rms_level_db` | Float | Yes | RMS level in dBFS |
| `crest_factor_db` | Float | No | Crest factor |
| `dynamic_range_db` | Float | Yes | Dynamic range |
| `loudness_integrated_lufs` | Float | Yes | Integrated loudness |
| `loudness_range_lu` | Float | No | Loudness range |
| `true_peak_dbtp` | Float | No | True peak level |
| `silence_detected` | Boolean | Yes | Silence segments detected |
| `silence_total_duration_s` | Float | No | Total silence duration |
| `silence_ratio` | Float | No | Ratio of silence |
| `dc_offset` | Float | No | DC offset value |
| `spectral_centroid_mean_hz` | Float | No | Mean spectral centroid |
| `spectral_centroid_std_hz` | Float | No | Std of spectral centroid |
| `spectral_bandwidth_hz` | Float | No | Spectral bandwidth |
| `spectral_rolloff_hz` | Float | No | Spectral rolloff frequency |
| `zero_crossing_rate` | Float | No | Zero-crossing rate |
| `f0_mean_hz` | Float | No | Mean fundamental frequency |
| `f0_std_hz` | Float | No | Std of fundamental frequency |
| `f0_range_hz` | Float | No | F0 range (max - min) |
| `corruption_detected` | Boolean | Yes | File corruption flag |
| `corruption_type` | String | No | Type of corruption if any |
| `overall_quality_score` | Float | Yes | Computed quality score (0-10) |
| `quality_grade` | Enum | Yes | `excellent`, `good`, `acceptable`, `poor`, `reject` |
| `pass_validation` | Boolean | Yes | Passes validation criteria |
| `validation_issues` | Text | No | List of validation issues |
| `created_at` | Datetime | Yes | Analysis timestamp |

---

## 5. Instruments Catalog (instruments_catalog.csv)

### Schema Definition

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `instrument_id` | String | Yes | Unique instrument ID (format: `INST_TYPE_NNN`) |
| `instrument_type` | Enum | Yes | `phin`, `khaen` |
| `owner_name` | String | Yes | Name of instrument owner |
| `maker_name` | String | No | Name of instrument maker |
| `manufacture_year` | Integer | No | Year instrument was made |
| `manufacture_location` | String | No | Where it was made |
| `wood_type` | String | No | Type of wood used |
| `string_material` | String | No | String material (for Phin) |
| `pipe_material` | String | No | Pipe material (for Khaen) |
| `number_of_strings` | Integer | No | Number of strings |
| `number_of_pipes` | Integer | No | Number of pipes |
| `scale_length_cm` | Float | No | Scale length |
| `total_length_cm` | Float | No | Total instrument length |
| `weight_kg` | Float | No | Weight in kg |
| `tuning_standard` | String | No | Standard tuning |
| `condition` | Enum | No | `excellent`, `good`, `fair`, `poor` |
| `estimated_value_thb` | Float | No | Estimated value in Baht |
| `historical_significance` | Text | No | Historical notes |
| `photo_paths` | String | No | Comma-separated photo paths |
| `used_in_sessions` | String | No | Comma-separated session IDs |
| `notes` | Text | No | Additional notes |
| `created_at` | Datetime | Yes | Record creation |
| `updated_at` | Datetime | Yes | Last update |

---

## Data Validation Rules / กฎการตรวจสอบข้อมูล

### Required Validations

1. **file_id Format**: Must match pattern `^(PHIN|KHAEN|ENS)_\d{8}_\d{3}$`
2. **Durations**: `3.0 <= duration_seconds <= 60.0`
3. **Sample Rate**: Must be `22050` Hz (after processing)
4. **Bit Depth**: Must be `16` bit (after processing)
5. **Channels**: Must be `1` (mono, after processing)
6. **Quality Score**: `0.0 <= quality_score <= 10.0`
7. **SNR**: `snr_db >= 30.0` (minimum requirement)
8. **Clipping**: `clipping_ratio < 0.01` (less than 1%)
9. **Dataset Split**: Must sum to 100% across all files
10. **Dates**: `recording_date <= annotation_date <= updated_at`

### Referential Integrity

- `performer_id` must exist in `performers.csv`
- `recording_session_id` must exist in `recording_sessions.csv`
- `file_id` in `quality_metrics.csv` must exist in `metadata.csv`
- `augmented_from` must be a valid `file_id` if not null

---

## Usage Examples / ตัวอย่างการใช้งาน

### Loading Metadata in Python

```python
import pandas as pd

# Load all metadata
metadata = pd.read_csv('metadata/metadata.csv')
performers = pd.read_csv('metadata/performers.csv')
sessions = pd.read_csv('metadata/recording_sessions.csv')
quality = pd.read_csv('metadata/quality_metrics.csv')

# Filter high-quality Phin recordings
phin_quality = metadata[
    (metadata['instrument'] == 'phin') &
    (metadata['quality_score'] >= 8.0) &
    (metadata['snr_db'] >= 35.0)
]

# Join with performer info
phin_with_performers = phin_quality.merge(
    performers,
    on='performer_id',
    how='left'
)

# Get recordings from specific mode
thang_san = metadata[metadata['musical_mode'] == 'thang_san']
```

---

## Maintenance / การบำรุงรักษา

### Update Frequency
- **metadata.csv**: Updated with each new recording
- **performers.csv**: Updated when new performers join
- **recording_sessions.csv**: Updated after each session
- **quality_metrics.csv**: Updated after quality analysis
- **instruments_catalog.csv**: Updated when new instruments are used

### Backup Strategy
- Daily backups to cloud storage (S3/Google Cloud)
- Version control with DVC
- Weekly snapshots to Zenodo

---

## Version History / ประวัติการแก้ไข

- **v1.0.0** (2025-01-21): Initial schema design
- Future versions will be documented here

---

**Last Updated**: 2025-01-21  
**Schema Version**: 1.0.0  
**Maintained by**: [Your Name/Team]
