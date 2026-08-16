#!/usr/bin/env python3
"""
Complete test script for Resume Screening Agent
Tests the full pipeline with multiple resumes
"""

import os
import json
from src.resume_parser import ResumeParser
from src.jd_analyzer import JDAnalyzer
from src.skill_extractor import SkillExtractor
from src.matcher import ResumeJDMatcher
from src.scorer import ResumeScorer
from src.ranking import CandidateRanker

def main():
    print("Running Complete Resume Screening Test")
    print("=" * 60)
    
    # Initialize components
    parser = ResumeParser()
    jd_analyzer = JDAnalyzer()
    skill_extractor = SkillExtractor()
    matcher = ResumeJDMatcher()
    scorer = ResumeScorer()
    ranker = CandidateRanker()
    
    try:
        # Step 1: Analyze job description
        print("📋 Step 1: Analyzing job description...")
        with open('data/job_description/sample_jd.txt', 'r', encoding='utf-8') as f:
            jd_text = f.read()
        
        jd_analysis = jd_analyzer.analyze_job_description(jd_text)
        print(f"   ✅ Found {len(jd_analysis['all_skills'])} required skills")
        print(f"   ✅ Minimum experience: {jd_analysis['min_experience_years']} years")
        print(f"   ✅ Education requirements: {len(jd_analysis['education_requirements'])}")
        
        # Step 2: Process all resumes
        print("\n📄 Step 2: Processing resumes...")
        resume_dir = 'data/resumes'
        resume_files = [f for f in os.listdir(resume_dir) if f.endswith('.txt')]
        print(f"   Found {len(resume_files)} resume files")
        
        candidates_data = []
        
        for i, resume_file in enumerate(resume_files, 1):
            print(f"   Processing {i}/{len(resume_files)}: {resume_file}")
            
            # Parse resume
            resume_path = os.path.join(resume_dir, resume_file)
            resume_data = parser.parse_resume(resume_path)
            
            # Extract skills
            skills = skill_extractor.extract_skills(resume_data.get('text', ''))
            resume_data['skills'] = skills
            
            # Calculate match
            match_result = matcher.calculate_overall_match(resume_data, jd_analysis)
            
            # Calculate detailed scores
            detailed_scores = scorer.calculate_final_score(match_result)
            
            candidates_data.append({
                'resume_data': resume_data,
                'match_result': match_result,
                'detailed_scores': detailed_scores
            })
            
            print(f"     - {resume_data.get('name', 'Unknown')}: {match_result.get('overall_score', 0):.1f}/100")
        
        # Step 3: Rank candidates
        print(f"\n🏆 Step 3: Ranking {len(candidates_data)} candidates...")
        ranked_candidates = ranker.rank_candidates(candidates_data)
        
        # Display top candidates
        print("\n🎯 TOP 5 CANDIDATES:")
        print("-" * 60)
        for i, candidate in enumerate(ranked_candidates[:5], 1):
            resume_data = candidate.get('resume_data', {})
            match_result = candidate.get('match_result', {})
            
            name = resume_data.get('name', 'Unknown')
            score = match_result.get('overall_score', 0)
            recommendation = match_result.get('recommendation', 'Unknown')
            skills_match = match_result.get('skill_match', {}).get('match_percentage', 0)
            experience = resume_data.get('years_experience', 0)
            
            print(f"{i:2d}. {name:<20} | Score: {score:5.1f} | Skills: {skills_match:4.1f}% | Exp: {experience}y | {recommendation}")
        
        # Step 4: Generate detailed results
        print(f"\n📊 Step 4: Generating detailed results...")
        detailed_results = ranker.generate_detailed_results(ranked_candidates, jd_analysis)
        
        # Step 5: Export results
        print(f"\n💾 Step 5: Exporting results...")
        
        # Create outputs directory if it doesn't exist
        os.makedirs('outputs', exist_ok=True)
        
        # Export to CSV
        csv_file = ranker.export_to_csv(ranked_candidates, 'test_results.csv')
        if csv_file:
            print(f"   ✅ CSV exported to: {csv_file}")
        
        # Export to JSON
        json_file = ranker.export_to_json(detailed_results, 'test_results.json')
        if json_file:
            print(f"   ✅ JSON exported to: {json_file}")
        
        # Summary statistics
        print(f"\n📈 SUMMARY STATISTICS:")
        scores = [c.get('match_result', {}).get('overall_score', 0) for c in ranked_candidates]
        avg_score = sum(scores) / len(scores) if scores else 0
        max_score = max(scores) if scores else 0
        min_score = min(scores) if scores else 0
        
        strong_matches = sum(1 for s in scores if s >= 80)
        good_matches = sum(1 for s in scores if 65 <= s < 80)
        moderate_matches = sum(1 for s in scores if 50 <= s < 65)
        low_matches = sum(1 for s in scores if s < 50)
        
        print(f"   Total Candidates: {len(ranked_candidates)}")
        print(f"   Average Score: {avg_score:.1f}")
        print(f"   Score Range: {min_score:.1f} - {max_score:.1f}")
        print(f"   Strong Matches (80+): {strong_matches}")
        print(f"   Good Matches (65-79): {good_matches}")
        print(f"   Moderate Matches (50-64): {moderate_matches}")
        print(f"   Low Matches (<50): {low_matches}")
        
        print(f"\n🎉 Complete test finished successfully!")
        print(f"   Processed {len(ranked_candidates)} candidates")
        print(f"   Results exported to 'outputs/' directory")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)