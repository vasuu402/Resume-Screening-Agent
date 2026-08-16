# Resume Screening Agent

**AI-Powered Resume Analysis for the ROOMAN Challenge**

## Overview

The Resume Screening Agent is a complete, working system that automates the resume screening process by analyzing resumes against job descriptions. Built for the ROOMAN AI Challenge, this application uses transparent NLP techniques to match candidates with job requirements, calculate relevance scores, rank candidates, and provide detailed explanations for each score.

## Features

### Core Capabilities
- **Multi-format Resume Parsing**: Supports PDF, DOCX, and TXT files
- **Job Description Analysis**: Extracts required skills, experience, and education requirements
- **Skill Extraction**: Identifies 200+ technical and soft skills from resumes
- **NLP Similarity Matching**: Uses TF-IDF and cosine similarity for text analysis
- **Experience Matching**: Calculates years of experience and compares with requirements
- **Education Analysis**: Matches educational qualifications with job requirements
- **Transparent Scoring**: Explainable methodology with configurable weights
- **Candidate Ranking**: Sorts candidates from highest to lowest match
- **Export Functionality**: Results available in CSV and JSON formats

### User Interface
- **Clean Streamlit Interface**: Easy-to-use web application
- **Real-time Processing**: Process 10+ resumes simultaneously  
- **Interactive Results**: Detailed candidate analysis with score breakdowns
- **Configurable Scoring**: Adjust weights for different components
- **Export Options**: Download results for further analysis

### Technical Architecture
- **Modular Design**: Separate modules for parsing, analysis, matching, and ranking
- **Error Handling**: Graceful handling of invalid or corrupted files
- **Scalable Processing**: Efficient handling of large resume batches
- **Optional LLM Integration**: Enhanced explanations when API key provided

## Architecture

```
Resume/JD Input
     ↓
Document Parser (PDF/DOCX/TXT)
     ↓
Information Extraction (Skills, Experience, Education)
     ↓
Job Description Analysis (Required Skills, Experience)
     ↓
Skill Matching (Keyword Comparison)
     ↓
TF-IDF + Cosine Similarity (NLP Analysis)
     ↓
Score Calculation (Weighted Components)
     ↓
Candidate Ranking (Highest to Lowest)
     ↓
AI Explanation (Optional LLM Enhancement)
     ↓
CSV/JSON Output
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step-by-step Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd resume-screening-agent
```

2. **Create virtual environment**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables (Optional)**
```bash
copy .env.example .env
# Add your OpenAI API key to .env if you want enhanced LLM features
```

## Running the Application

### Start the Streamlit Application
```bash
streamlit run app.py
```

The application will open in your web browser at `http://localhost:8501`

### Using the Application

1. **Section 1 - Job Description**: 
   - Paste job description text directly, or
   - Upload a TXT/PDF/DOCX file containing the job description

2. **Section 2 - Resume Upload**:
   - Upload multiple resume files (PDF, DOCX, or TXT format)
   - Supports batch processing of 10+ resumes

3. **Section 3 - Analysis**:
   - Click "Screen Resumes" to start processing
   - View ranked results in interactive table
   - Explore detailed candidate analysis
   - Download results in CSV or JSON format

## Scoring Methodology

### Transparent 100-Point System

The scoring system uses four weighted components:

```
Final Score = (Skills Match × 0.50) + 
              (NLP Similarity × 0.25) + 
              (Experience Match × 0.15) + 
              (Education Match × 0.10)
```

### Component Details

**Skills Match (50 points)**
- Compares resume skills with job requirements
- Uses keyword matching and partial string matching
- Score = (Matched Skills / Required Skills) × 100

**NLP Similarity (25 points)**  
- TF-IDF vectorization of resume and job description
- Cosine similarity calculation
- Score = Cosine Similarity × 100

**Experience Match (15 points)**
- Compares years of experience with requirements
- Full points for meeting requirements, bonus for exceeding
- Proportional scoring for insufficient experience

**Education Match (10 points)**
- Matches degree requirements with candidate education
- Percentage based on requirements met
- Full points if no specific requirements stated

### Recommendation Categories
- **Strong Match**: 80-100 points
- **Good Match**: 65-79 points  
- **Moderate Match**: 50-64 points
- **Low Match**: 0-49 points

## Sample Data

### Sample Job Description
The system includes a realistic sample job description for a "Junior Data Analyst / AI Research Associate" position requiring:

**Technical Skills**: Python, SQL, Machine Learning, Data Analysis, Pandas, NumPy, Power BI, Tableau, Statistical Analysis

**Education**: Bachelor's or Master's degree in Computer Science, Data Science, Statistics, Mathematics, or Engineering

**Experience**: 1-3 years in data analysis or business intelligence

### Sample Resumes
Includes 12 diverse candidate profiles:

1. **Sarah Johnson** - MS Data Science, 2 years experience, strong technical skills
2. **Michael Chen** - Recent BS Statistics graduate, basic skills  
3. **Emily Rodriguez** - Senior analyst with 3+ years, expert-level skills
4. **David Kim** - Engineering graduate transitioning to data analysis
5. **Jennifer Zhang** - MS Statistics, 4 years consulting experience
6. **Alex Taylor** - Business analyst with 2 years retail analytics
7. **Maria Gonzalez** - Recent Data Science graduate, strong academic background
8. **Robert Wilson** - MBA consultant transitioning to data analytics
9. **Lisa Anderson** - MPH Biostatistics, 1 year healthcare analytics
10. **Carlos Martinez** - Software engineer transitioning to data analysis
11. **Priya Patel** - Marketing analyst with basic data skills
12. **James Brown** - Finance professional learning data analysis

## Project Structure

```
resume-screening-agent/
│
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore rules
│
├── data/
│   ├── job_description/
│   │   └── sample_jd.txt          # Sample job description
│   │
│   └── resumes/                    # Sample resume files
│       ├── candidate1_sarah_johnson.txt
│       ├── candidate2_michael_chen.txt
│       └── ... (10+ sample resumes)
│
├── src/
│   ├── __init__.py
│   ├── resume_parser.py            # Resume text extraction
│   ├── jd_analyzer.py              # Job description analysis
│   ├── skill_extractor.py          # Skill identification
│   ├── matcher.py                  # NLP similarity matching
│   ├── scorer.py                   # Scoring methodology
│   ├── ranking.py                  # Candidate ranking
│   └── llm_helper.py               # Optional LLM integration
│
├── outputs/                        # Generated results
│   ├── ranked_candidates.csv       # CSV export
│   └── ranked_candidates.json      # JSON export
│
└── tests/                          # Unit tests
    └── test_matcher.py             # Sample test file
```

## Design Decisions

### Why TF-IDF and Cosine Similarity?
- **Deterministic**: Produces consistent, reproducible scores
- **Interpretable**: Easy to understand and explain to stakeholders
- **Efficient**: Fast processing for large batches of resumes
- **Proven**: Industry-standard technique for document similarity
- **No Training Required**: Works without labeled data or model training

### Why Keyword-Based Skill Matching?
- **Transparent**: Clear logic that can be audited and explained
- **Customizable**: Easy to add new skills or modify matching rules
- **Reliable**: Doesn't depend on external APIs or models
- **Fast**: Instant processing without network calls

### Modular Architecture Benefits
- **Maintainable**: Each component has single responsibility
- **Testable**: Individual modules can be tested independently  
- **Extensible**: Easy to add new features or modify existing ones
- **Reusable**: Components can be used in other applications

## Configuration

### Scoring Weights
Adjust the scoring weights through the sidebar in the Streamlit interface:
- Skills Weight: 0.0 - 1.0 (default: 0.50)
- NLP Similarity Weight: 0.0 - 1.0 (default: 0.25) 
- Experience Weight: 0.0 - 1.0 (default: 0.15)
- Education Weight: 0.0 - 1.0 (default: 0.10)

*Note: Weights must sum to 1.0*

### Environment Variables
```bash
# Optional - for enhanced resume parsing and explanations
OPENAI_API_KEY=your_openai_api_key_here
```

## Sample Input and Output

### Sample Job Description
```text
Job Title: Junior Data Analyst / AI Research Associate

Required Skills:
• Python, SQL, Machine Learning, Power BI, Tableau
• Statistical analysis and hypothesis testing
• 1-3 years experience in data analysis
• Bachelor's degree in Computer Science or related field
```

### Sample Output
| Rank | Name | Score | Skills Match | Experience | Recommendation |
|------|------|-------|-------------|------------|----------------|
| 1 | Emily Rodriguez | 91.5 | 95% | 3 years | Strong Match |
| 2 | Sarah Johnson | 87.2 | 90% | 2 years | Strong Match |
| 3 | Jennifer Zhang | 84.1 | 87% | 4 years | Good Match |
| 4 | Carlos Martinez | 76.3 | 82% | 4 years | Good Match |
| 5 | Lisa Anderson | 72.8 | 75% | 1 years | Good Match |

## Limitations

### Technical Limitations
- **Keyword-based skill extraction** may miss skills described differently
- **TF-IDF similarity** doesn't capture semantic meaning like modern embeddings
- **Experience extraction** relies on pattern matching and may miss nuanced descriptions
- **File format dependencies** - some PDFs may not extract text properly

### Scope Limitations
- **Screening assistance only** - should not make final hiring decisions
- **No bias detection** - doesn't identify or correct for algorithmic bias
- **English language only** - not designed for multilingual resumes
- **Technical roles focus** - optimized for data/technical positions

### Ethical Considerations
- **Human oversight required** - all decisions should involve human judgment
- **Protected attributes** - system doesn't consider race, gender, age, etc.
- **False positives/negatives** - some qualified candidates may score low due to format/wording
- **Limited context** - doesn't consider company culture fit or soft skills depth

## Future Improvements

### Technical Enhancements
- **Semantic embeddings** using BERT or similar models for better text understanding
- **Named entity recognition** for more accurate skill and experience extraction
- **Machine learning** for dynamic scoring weight optimization
- **Real-time processing** with streaming data pipelines
- **Multi-language support** for international candidates

### Feature Additions
- **Bias detection and mitigation** tools
- **Interview scheduling** integration
- **Candidate ranking explanations** with detailed rationale
- **Historical performance tracking** to improve scoring accuracy
- **Integration APIs** for ATS (Applicant Tracking Systems)

### User Experience
- **Advanced filtering** by skills, experience, education
- **Batch processing UI** for HR teams
- **Mobile-responsive design** for on-the-go access
- **Role-based access control** for different user types
- **Audit trails** for compliance and tracking

## Testing

### Run Tests
```bash
python -m pytest tests/ -v
```

### Test Coverage
The system includes tests for:
- PDF and DOCX text extraction
- Skill extraction accuracy
- TF-IDF similarity calculation  
- Score calculation methodology
- Candidate ranking logic
- Error handling for invalid files

### Manual Testing Checklist
- [ ] Process 10+ resumes successfully
- [ ] Handle invalid/corrupted files gracefully
- [ ] Export CSV and JSON results
- [ ] Verify scoring calculations manually
- [ ] Test with different job descriptions
- [ ] Validate ranking order

## Deployment

### Local Deployment
The application runs locally using Streamlit. For production deployment, consider:

- **Cloud platforms**: AWS, Azure, Google Cloud
- **Containerization**: Docker for consistent environments
- **Web frameworks**: FastAPI or Flask for API-first deployment
- **Database integration**: PostgreSQL or MongoDB for data persistence
- **Authentication**: User management and access control

### Performance Considerations
- **Memory usage**: Large PDFs may require additional RAM
- **Processing time**: 10 resumes typically process in under 30 seconds
- **Concurrent users**: Streamlit supports multiple simultaneous sessions
- **Scalability**: Consider async processing for large batches

## Contributing

### Development Setup
1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

### Code Standards
- Follow PEP 8 Python style guidelines
- Add docstrings to all functions and classes  
- Include type hints where appropriate
- Write unit tests for new functionality
- Update README for new features

## License

This project is created for the ROOMAN AI Challenge. Please check with the challenge organizers regarding licensing and usage rights.

## Support

For questions, issues, or feature requests:
1. Check existing GitHub issues
2. Create new issue with detailed description
3. Include sample files and error messages
4. Specify your operating system and Python version

## Acknowledgments

- Built for the ROOMAN AI Challenge
- Uses scikit-learn for NLP processing
- Streamlit for user interface
- PyPDF2 and python-docx for document parsing
- Sample resumes created with fictional candidate information

---

**Disclaimer**: This resume screening system is designed as a demonstration tool for the ROOMAN AI Challenge. It should be used as a screening assistance tool only and should not make final hiring decisions. Always involve human judgment in recruitment processes and ensure compliance with applicable employment laws and regulations.