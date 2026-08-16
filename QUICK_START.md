# Resume Screening Agent - Quick Start Guide

## What is this?

A complete AI-powered resume screening system built for the ROOMAN AI Challenge. It analyzes resumes against job descriptions, calculates relevance scores, ranks candidates, and provides detailed explanations.

## ⚡ Quick Start (5 minutes)

### 1. Verify Installation
```bash
python verify_installation.py
```

### 2. Run the Application
```bash
streamlit run app.py
```

### 3. Open in Browser
Navigate to `http://localhost:8501`

### 4. Test with Sample Data
- Use the sample job description from `data/job_description/sample_jd.txt`
- Upload sample resumes from `data/resumes/` folder
- Click "Screen Resumes"

## 🎯 Key Features

✅ **Multi-format Support**: PDF, DOCX, TXT  
✅ **Transparent Scoring**: Explainable 100-point system  
✅ **Batch Processing**: Handle 10+ resumes simultaneously  
✅ **Export Results**: CSV and JSON output  
✅ **Configurable Weights**: Adjust scoring components  

## 📊 Scoring System

- **Skills (50%)**: Keyword matching against job requirements
- **NLP Similarity (25%)**: TF-IDF cosine similarity
- **Experience (15%)**: Years of experience matching
- **Education (10%)**: Qualification matching

## 📁 What's Included

- **12 Sample Resumes**: Diverse candidates with different skill levels
- **Sample Job Description**: Junior Data Analyst / AI Research Associate
- **Complete Source Code**: Modular, well-documented Python
- **Unit Tests**: Verify functionality
- **Export Functionality**: CSV/JSON results

## 🏆 Sample Results

| Rank | Name | Score | Skills Match | Experience | Recommendation |
|------|------|-------|-------------|------------|----------------|
| 1 | Jennifer Zhang | 60.3 | 69.6% | 4 years | Moderate Match |
| 2 | Emily Rodriguez | 59.1 | 60.9% | 3 years | Moderate Match |
| 3 | Sarah Johnson | 59.0 | 69.6% | 2 years | Moderate Match |

## 🔧 Troubleshooting

**If Streamlit won't start:**
```bash
pip install streamlit --upgrade
streamlit run app.py
```

**If dependencies fail:**
```bash
pip install -r requirements.txt --upgrade
```

**If you get import errors:**
```bash
python verify_installation.py
```

## 🎉 Next Steps

1. **Try your own job descriptions** - paste or upload real JDs
2. **Upload your own resumes** - test with actual candidate files  
3. **Adjust scoring weights** - use the sidebar to customize
4. **Export results** - download CSV/JSON for further analysis
5. **Review the code** - explore the modular architecture

## 📚 Full Documentation

See `README.md` for complete technical documentation, architecture details, and advanced usage.

## ⚠️ Important Notes

- This is a **screening assistance tool** - not for final hiring decisions
- Results should be reviewed by human recruiters
- System doesn't consider protected attributes
- Optimized for technical/data roles

---

**Built for the ROOMAN AI Challenge**  
Complete, working, interview-ready resume screening system.