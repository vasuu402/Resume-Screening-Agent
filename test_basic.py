#!/usr/bin/env python3
"""
Basic functionality test script for Resume Screening Agent
"""

from src.resume_parser import ResumeParser
from src.jd_analyzer import JDAnalyzer
from src.skill_extractor import SkillExtractor
from src.matcher import ResumeJDMatcher

def main():
    print("Testing Resume Screening Agent...")
    print("=" * 50)
    
    # Initialize components
    parser = ResumeParser()
    jd_analyzer = JDAnalyzer()
    skill_extractor = SkillExtractor()
    matcher = ResumeJDMatcher()
    
    try:
        # Read sample job description
        with open('data/job_description/sample_jd.txt', 'r', encoding='utf-8') as f:
            jd_text = f.read()
        
        # Analyze job description
        jd_analysis = jd_analyzer.analyze_job_description(jd_text)
        print(f"✅ JD Analysis: Found {len(jd_analysis['all_skills'])} skills")
        print(f"   Required skills: {jd_analysis['all_skills'][:5]}...")
        print(f"   Min experience: {jd_analysis['min_experience_years']} years")
        
        # Parse a sample resume
        resume_data = parser.parse_resume('data/resumes/candidate1_sarah_johnson.txt')
        print(f"✅ Resume: {resume_data['name']} - {resume_data['email']}")
        print(f"   Experience: {resume_data['years_experience']} years")
        
        # Extract skills
        skills = skill_extractor.extract_skills(resume_data['text'])
        resume_data['skills'] = skills
        print(f"✅ Extracted {len(skills)} skills from resume")
        
        # Calculate match
        match_result = matcher.calculate_overall_match(resume_data, jd_analysis)
        print(f"✅ Overall Match Score: {match_result['overall_score']:.1f}/100")
        print(f"   Recommendation: {match_result['recommendation']}")
        print(f"   Skills Match: {match_result['skill_match']['match_percentage']:.1f}%")
        print(f"   NLP Similarity: {match_result['nlp_similarity']:.1f}%")
        
        print("\n🎉 Basic functionality test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)