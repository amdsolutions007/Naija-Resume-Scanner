#!/usr/bin/env python3
"""
Naija-Resume-Scanner - The ATS Breaker
AI-Powered Resume Optimization for Nigerian Job Seekers

Helps graduates beat Applicant Tracking Systems (ATS) and get interviews with:
- Resume text extraction from PDF
- Keyword matching against job descriptions
- ATS Match Score (0-100%)
- Missing keywords detection
- Optimization recommendations
"""

import re
import json
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from collections import Counter


class NaijaResumeScanner:
    """
    ATS optimization tool for Nigerian job seekers
    
    Features:
    - Extract text from PDF resumes (using pdfplumber)
    - Analyze keyword match against job descriptions
    - Calculate ATS Match Score (0-100%)
    - Identify missing critical keywords
    - Generate optimization recommendations
    """
    
    def __init__(self):
        """Initialize the resume scanner"""
        self.stop_words = self._load_stop_words()
        print("📄 Naija-Resume-Scanner initialized")
        print("   Ready to analyze resumes for ATS optimization")
    
    def _load_stop_words(self) -> set:
        """Load common stop words to exclude from keyword matching"""
        return {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'will', 'with', 'i', 'you', 'we', 'they', 'this',
            'or', 'but', 'not', 'can', 'may', 'should', 'would', 'could'
        }
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from a PDF resume
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text as string
        """
        try:
            import pdfplumber
        except ImportError:
            raise ImportError(
                "pdfplumber not installed. Install with: pip install pdfplumber"
            )
        
        pdf_file = Path(pdf_path)
        if not pdf_file.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        text = []
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        
        return '\n'.join(text)
    
    def extract_keywords(self, text: str, min_length: int = 3) -> List[str]:
        """
        Extract keywords from text
        
        Args:
            text: Input text
            min_length: Minimum keyword length
            
        Returns:
            List of keywords (lowercase, deduplicated)
        """
        # Convert to lowercase
        text = text.lower()
        
        # Extract words (alphanumeric + some special chars for tech terms)
        words = re.findall(r'\b[a-z0-9#+.]+\b', text)
        
        # Filter: min length, not stop words
        keywords = [
            word for word in words
            if len(word) >= min_length and word not in self.stop_words
        ]
        
        return keywords
    
    def extract_skills_and_technologies(self, text: str) -> List[str]:
        """
        Extract technical skills and technologies from text
        
        Args:
            text: Input text
            
        Returns:
            List of detected skills/technologies
        """
        # Common technical skills (Nigerian job market focus)
        tech_patterns = [
            # Programming languages
            r'\b(python|java|javascript|typescript|php|ruby|c\+\+|c#|swift|kotlin|go|rust)\b',
            # Web frameworks
            r'\b(react|angular|vue|django|flask|laravel|spring|express|node\.?js)\b',
            # Databases
            r'\b(mysql|postgresql|mongodb|redis|oracle|sql server|firebase)\b',
            # Cloud & DevOps
            r'\b(aws|azure|gcp|docker|kubernetes|jenkins|git|github|gitlab)\b',
            # Data Science
            r'\b(pandas|numpy|tensorflow|pytorch|scikit-learn|tableau|power bi)\b',
            # Mobile
            r'\b(android|ios|flutter|react native|xamarin)\b',
            # Others
            r'\b(excel|powerpoint|photoshop|figma|sketch|jira|agile|scrum)\b'
        ]
        
        skills = []
        text_lower = text.lower()
        
        for pattern in tech_patterns:
            matches = re.findall(pattern, text_lower)
            skills.extend(matches)
        
        return list(set(skills))
    
    def scan_resume(
        self,
        pdf_path: str,
        job_description: str,
        weights: Optional[Dict[str, float]] = None
    ) -> Dict:
        """
        Scan resume against job description for ATS optimization
        
        Args:
            pdf_path: Path to resume PDF
            job_description: Job description text
            weights: Optional custom scoring weights
            
        Returns:
            Dictionary with:
            {
                "match_score": 0-100,
                "ats_verdict": "Excellent" | "Good" | "Fair" | "Poor",
                "matched_keywords": [...],
                "missing_keywords": [...],
                "matched_skills": [...],
                "missing_skills": [...],
                "recommendations": [...]
            }
            
        Example:
            >>> scanner = NaijaResumeScanner()
            >>> result = scanner.scan_resume("resume.pdf", "Job requires React, Python, AWS")
            >>> print(result['match_score'])
            75
        """
        # Default weights
        if weights is None:
            weights = {
                'keyword_match': 0.6,
                'skill_match': 0.4
            }
        
        # Extract resume text
        print(f"📄 Extracting text from {Path(pdf_path).name}...")
        resume_text = self.extract_text_from_pdf(pdf_path)
        
        # Extract keywords
        print("🔍 Analyzing keywords...")
        resume_keywords = set(self.extract_keywords(resume_text))
        job_keywords = set(self.extract_keywords(job_description))
        
        # Extract skills
        print("🛠️  Detecting technical skills...")
        resume_skills = set(self.extract_skills_and_technologies(resume_text))
        job_skills = set(self.extract_skills_and_technologies(job_description))
        
        # Calculate matches
        matched_keywords = resume_keywords & job_keywords
        missing_keywords = job_keywords - resume_keywords
        matched_skills = resume_skills & job_skills
        missing_skills = job_skills - resume_skills
        
        # Calculate scores
        keyword_score = 0
        if job_keywords:
            keyword_score = (len(matched_keywords) / len(job_keywords)) * 100
        
        skill_score = 0
        if job_skills:
            skill_score = (len(matched_skills) / len(job_skills)) * 100
        elif resume_skills:
            skill_score = 100  # No skills required, but candidate has some
        
        # Weighted match score
        match_score = (
            keyword_score * weights['keyword_match'] +
            skill_score * weights['skill_match']
        )
        match_score = min(match_score, 100)  # Cap at 100
        
        # ATS Verdict
        if match_score >= 80:
            verdict = "🎉 EXCELLENT"
            verdict_desc = "Very likely to pass ATS"
        elif match_score >= 60:
            verdict = "✅ GOOD"
            verdict_desc = "Likely to pass ATS"
        elif match_score >= 40:
            verdict = "⚠️ FAIR"
            verdict_desc = "May pass ATS with optimization"
        else:
            verdict = "❌ POOR"
            verdict_desc = "Unlikely to pass ATS"
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            match_score,
            missing_keywords,
            missing_skills,
            resume_text
        )
        
        # Build result
        result = {
            "match_score": round(match_score, 1),
            "ats_verdict": verdict,
            "verdict_description": verdict_desc,
            "keyword_score": round(keyword_score, 1),
            "skill_score": round(skill_score, 1),
            "matched_keywords": sorted(list(matched_keywords))[:20],  # Top 20
            "missing_keywords": sorted(list(missing_keywords))[:20],
            "matched_skills": sorted(list(matched_skills)),
            "missing_skills": sorted(list(missing_skills)),
            "recommendations": recommendations,
            "stats": {
                "resume_keywords": len(resume_keywords),
                "job_keywords": len(job_keywords),
                "matched_keywords": len(matched_keywords),
                "resume_skills": len(resume_skills),
                "job_skills": len(job_skills),
                "matched_skills": len(matched_skills)
            }
        }
        
        return result
    
    def _generate_recommendations(
        self,
        match_score: float,
        missing_keywords: set,
        missing_skills: set,
        resume_text: str
    ) -> List[str]:
        """Generate optimization recommendations"""
        recommendations = []
        
        # Score-based recommendations
        if match_score < 60:
            recommendations.append(
                "⚠️ CRITICAL: Match score below 60%. Heavily revise resume to include job-specific keywords."
            )
        
        # Missing keywords
        if missing_keywords:
            top_missing = sorted(list(missing_keywords))[:10]
            recommendations.append(
                f"📝 Add these keywords: {', '.join(top_missing)}"
            )
        
        # Missing skills
        if missing_skills:
            recommendations.append(
                f"🛠️ Highlight these skills if you have them: {', '.join(sorted(list(missing_skills)))}"
            )
        
        # Resume length check (rough estimate)
        word_count = len(resume_text.split())
        if word_count < 300:
            recommendations.append(
                "📄 Resume too short (< 300 words). Add more details about your experience."
            )
        elif word_count > 1000:
            recommendations.append(
                "📄 Resume too long (> 1000 words). ATS may truncate. Keep it concise."
            )
        
        # Contact info check
        if not re.search(r'\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b', resume_text.lower()):
            recommendations.append(
                "📧 Add email address to resume (ATS looks for contact info)"
            )
        
        if not re.search(r'\b\d{10,11}\b', resume_text):
            recommendations.append(
                "📱 Add phone number to resume (Nigerian format: 08012345678)"
            )
        
        # If perfect score
        if match_score >= 90:
            recommendations.append(
                "🎉 Excellent match! Your resume is well-optimized for this role."
            )
        
        return recommendations
    
    def format_result(self, result: Dict) -> str:
        """
        Format scan result for display
        
        Args:
            result: Result from scan_resume()
            
        Returns:
            Formatted string
        """
        output = []
        output.append("=" * 70)
        output.append("📄 NAIJA-RESUME-SCANNER - ATS OPTIMIZATION REPORT")
        output.append("=" * 70)
        output.append("")
        
        # Match Score
        score = result['match_score']
        score_bar = "█" * int(score / 2.5) + "░" * (40 - int(score / 2.5))
        output.append(f"🎯 ATS MATCH SCORE: {score}%")
        output.append(f"   {score_bar}")
        output.append("")
        
        # Verdict
        output.append(f"📊 VERDICT: {result['ats_verdict']}")
        output.append(f"   {result['verdict_description']}")
        output.append("")
        
        # Breakdown
        output.append(f"📈 SCORE BREAKDOWN:")
        output.append(f"   Keyword Match: {result['keyword_score']}%")
        output.append(f"   Skill Match: {result['skill_score']}%")
        output.append("")
        
        # Stats
        stats = result['stats']
        output.append(f"📊 STATISTICS:")
        output.append(f"   Resume Keywords: {stats['resume_keywords']}")
        output.append(f"   Job Keywords: {stats['job_keywords']}")
        output.append(f"   Matched Keywords: {stats['matched_keywords']} / {stats['job_keywords']}")
        output.append(f"   Matched Skills: {stats['matched_skills']} / {stats['job_skills']}")
        output.append("")
        
        # Matched Keywords
        if result['matched_keywords']:
            output.append(f"✅ MATCHED KEYWORDS ({len(result['matched_keywords'])} shown):")
            output.append(f"   {', '.join(result['matched_keywords'][:15])}")
            output.append("")
        
        # Missing Keywords
        if result['missing_keywords']:
            output.append(f"❌ MISSING KEYWORDS ({len(result['missing_keywords'])} critical):")
            output.append(f"   {', '.join(result['missing_keywords'][:15])}")
            output.append("")
        
        # Matched Skills
        if result['matched_skills']:
            output.append(f"🛠️  MATCHED SKILLS:")
            output.append(f"   {', '.join(result['matched_skills'])}")
            output.append("")
        
        # Missing Skills
        if result['missing_skills']:
            output.append(f"⚠️  MISSING SKILLS:")
            output.append(f"   {', '.join(result['missing_skills'])}")
            output.append("")
        
        # Recommendations
        output.append(f"💡 RECOMMENDATIONS:")
        for i, rec in enumerate(result['recommendations'], 1):
            output.append(f"   {i}. {rec}")
        output.append("")
        
        output.append("=" * 70)
        output.append("📄 Naija-Resume-Scanner - Help 1,000 graduates get their first interview")
        
        return '\n'.join(output)


def main():
    """Command-line interface"""
    import sys
    
    print("📄 Naija-Resume-Scanner - The ATS Breaker")
    print("=" * 70)
    
    if len(sys.argv) < 3:
        print("\n📖 Usage:")
        print("  python scanner.py <resume.pdf> <job_description.txt>")
        print("\n💡 Example:")
        print("  python scanner.py samples/resume.pdf samples/job_description.txt")
        print("\n🔍 What it does:")
        print("  • Extracts text from your PDF resume")
        print("  • Compares keywords with job description")
        print("  • Calculates ATS Match Score (0-100%)")
        print("  • Shows missing keywords and skills")
        print("  • Gives optimization recommendations")
        return
    
    # Parse arguments
    resume_path = sys.argv[1]
    job_desc_path = sys.argv[2]
    
    # Load job description
    try:
        with open(job_desc_path, 'r', encoding='utf-8') as f:
            job_description = f.read()
    except FileNotFoundError:
        print(f"\n❌ Error: Job description file not found: {job_desc_path}")
        return
    except Exception as e:
        print(f"\n❌ Error reading job description: {e}")
        return
    
    # Initialize scanner
    scanner = NaijaResumeScanner()
    print()
    
    # Scan resume
    try:
        result = scanner.scan_resume(resume_path, job_description)
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        return
    except ImportError as e:
        print(f"\n❌ Error: {e}")
        print("\nInstall required package:")
        print("  pip install pdfplumber")
        return
    except Exception as e:
        print(f"\n❌ Error scanning resume: {e}")
        return
    
    # Print result
    print()
    print(scanner.format_result(result))
    
    # Export JSON
    output_file = Path(resume_path).stem + "_ats_report.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2)
    print(f"\n💾 Report saved: {output_file}")


if __name__ == '__main__':
    main()
