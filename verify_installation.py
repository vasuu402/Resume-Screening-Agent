#!/usr/bin/env python3
"""
Installation verification script for Resume Screening Agent
Checks all dependencies and core functionality
"""

import sys
import os
import importlib

def check_python_version():
    """Check if Python version is suitable"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} - Need Python 3.8+")
        return False

def check_dependencies():
    """Check if all required packages are available"""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        'streamlit',
        'pandas', 
        'numpy',
        'sklearn',
        'PyPDF2',
        'docx',
        'dotenv',
        'nltk',
        'regex'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'sklearn':
                importlib.import_module('sklearn')
            elif package == 'PyPDF2':
                importlib.import_module('PyPDF2')
            elif package == 'docx':
                importlib.import_module('docx')  
            elif package == 'dotenv':
                importlib.import_module('dotenv')
            else:
                importlib.import_module(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package}")
            missing_packages.append(package)
    
    return len(missing_packages) == 0, missing_packages

def check_project_structure():
    """Check if all required files and directories exist"""
    print("\n📁 Checking project structure...")
    
    required_items = [
        ('app.py', 'file'),
        ('requirements.txt', 'file'),
        ('README.md', 'file'),
        ('.env.example', 'file'),
        ('src/', 'dir'),
        ('src/__init__.py', 'file'),
        ('src/resume_parser.py', 'file'),
        ('src/jd_analyzer.py', 'file'),
        ('src/skill_extractor.py', 'file'),
        ('src/matcher.py', 'file'),
        ('src/scorer.py', 'file'),
        ('src/ranking.py', 'file'),
        ('src/llm_helper.py', 'file'),
        ('data/', 'dir'),
        ('data/job_description/', 'dir'),
        ('data/resumes/', 'dir'),
        ('outputs/', 'dir'),
        ('tests/', 'dir'),
        ('tests/test_matcher.py', 'file')
    ]
    
    missing_items = []
    
    for item, item_type in required_items:
        if item_type == 'file' and os.path.isfile(item):
            print(f"   ✅ {item}")
        elif item_type == 'dir' and os.path.isdir(item):
            print(f"   ✅ {item}")
        else:
            print(f"   ❌ {item}")
            missing_items.append(item)
    
    return len(missing_items) == 0, missing_items

def check_sample_data():
    """Check if sample data files exist"""
    print("\n📄 Checking sample data...")
    
    # Check job description
    jd_file = 'data/job_description/sample_jd.txt'
    if os.path.isfile(jd_file):
        with open(jd_file, 'r', encoding='utf-8') as f:
            jd_content = f.read()
        print(f"   ✅ Sample job description ({len(jd_content)} characters)")
    else:
        print(f"   ❌ Missing: {jd_file}")
        return False
    
    # Check resumes
    resume_dir = 'data/resumes'
    if os.path.isdir(resume_dir):
        resume_files = [f for f in os.listdir(resume_dir) if f.endswith('.txt')]
        if len(resume_files) >= 10:
            print(f"   ✅ Sample resumes ({len(resume_files)} files)")
        else:
            print(f"   ❌ Need at least 10 sample resumes, found {len(resume_files)}")
            return False
    else:
        print(f"   ❌ Missing: {resume_dir}")
        return False
    
    return True

def check_core_modules():
    """Test importing and basic functionality of core modules"""
    print("\n🔧 Checking core modules...")
    
    try:
        from src.resume_parser import ResumeParser
        from src.jd_analyzer import JDAnalyzer
        from src.skill_extractor import SkillExtractor
        from src.matcher import ResumeJDMatcher
        from src.scorer import ResumeScorer
        from src.ranking import CandidateRanker
        from src.llm_helper import LLMHelper
        
        print("   ✅ All core modules imported successfully")
        
        # Test basic functionality
        parser = ResumeParser()
        print("   ✅ ResumeParser initialized")
        
        jd_analyzer = JDAnalyzer()
        print("   ✅ JDAnalyzer initialized")
        
        skill_extractor = SkillExtractor()
        print("   ✅ SkillExtractor initialized")
        
        matcher = ResumeJDMatcher()
        print("   ✅ ResumeJDMatcher initialized")
        
        scorer = ResumeScorer()
        print("   ✅ ResumeScorer initialized")
        
        ranker = CandidateRanker()
        print("   ✅ CandidateRanker initialized")
        
        llm_helper = LLMHelper()
        print("   ✅ LLMHelper initialized")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error importing modules: {e}")
        return False

def run_basic_test():
    """Run a basic end-to-end test"""
    print("\n🧪 Running basic functionality test...")
    
    try:
        # Import required modules
        from src.resume_parser import ResumeParser
        from src.jd_analyzer import JDAnalyzer
        from src.skill_extractor import SkillExtractor
        from src.matcher import ResumeJDMatcher
        
        # Initialize
        parser = ResumeParser()
        jd_analyzer = JDAnalyzer()
        skill_extractor = SkillExtractor()
        matcher = ResumeJDMatcher()
        
        # Test JD analysis
        test_jd = "We need a Python developer with SQL and machine learning experience"
        jd_analysis = jd_analyzer.analyze_job_description(test_jd)
        print(f"   ✅ JD analysis: Found {len(jd_analysis['all_skills'])} skills")
        
        # Test resume parsing with sample file
        sample_resume = 'data/resumes/candidate1_sarah_johnson.txt'
        if os.path.exists(sample_resume):
            resume_data = parser.parse_resume(sample_resume)
            print(f"   ✅ Resume parsing: {resume_data['name']}")
            
            # Test skill extraction
            skills = skill_extractor.extract_skills(resume_data['text'])
            print(f"   ✅ Skill extraction: {len(skills)} skills found")
            
            # Test matching
            resume_data['skills'] = skills
            match_result = matcher.calculate_overall_match(resume_data, jd_analysis)
            score = match_result['overall_score']
            print(f"   ✅ Matching: Score {score:.1f}/100")
            
        return True
        
    except Exception as e:
        print(f"   ❌ Basic test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main verification function"""
    print("Resume Screening Agent - Installation Verification")
    print("=" * 60)
    
    all_checks_passed = True
    
    # Run all checks
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", lambda: check_dependencies()[0]),
        ("Project Structure", lambda: check_project_structure()[0]),
        ("Sample Data", check_sample_data),
        ("Core Modules", check_core_modules),
        ("Basic Functionality", run_basic_test)
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
            if not result:
                all_checks_passed = False
        except Exception as e:
            print(f"   ❌ {check_name} check failed with error: {e}")
            results.append((check_name, False))
            all_checks_passed = False
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY:")
    print("-" * 30)
    
    for check_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{check_name:<20} {status}")
    
    print("-" * 30)
    
    if all_checks_passed:
        print("🎉 ALL CHECKS PASSED!")
        print("\nYour Resume Screening Agent is ready to use!")
        print("\nTo start the application, run:")
        print("   streamlit run app.py")
        print("\nThen open your browser to http://localhost:8501")
    else:
        print("❌ SOME CHECKS FAILED!")
        print("\nPlease fix the issues above before running the application.")
        print("\nFor missing dependencies, run:")
        print("   pip install -r requirements.txt")
    
    return all_checks_passed

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)