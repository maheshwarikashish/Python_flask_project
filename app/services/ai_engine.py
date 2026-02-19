import os
import re
import spacy
from pdfminer.high_level import extract_text as extract_pdf_text
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load SpaCy
try:
    nlp = spacy.load("en_core_web_sm")
except:
    import subprocess
    import sys
    subprocess.run([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")

class ResumeParser:
    def __init__(self):
        self.skill_bank = ['python', 'java', 'javascript', 'html', 'css', 'react', 'flask', 'sql', 'aws', 'docker', 'git', 'pandas', 'numpy']

    def extract_text(self, filepath):
        ext = os.path.splitext(filepath)[1].lower()
        try:
            if ext == '.pdf': return extract_pdf_text(filepath)
            if ext == '.docx':
                doc = Document(filepath)
                return "\n".join([p.text for p in doc.paragraphs])
        except Exception as e:
            print(f"Extraction Error: {e}")
        return ""

    def validate_is_resume(self, text):
        headers = ['education', 'experience', 'projects', 'skills']
        found = [h for h in headers if h in text.lower()]
        return (len(found) >= 2), "Invalid Resume Format" if len(found) < 2 else None

    def analyze_resume_comprehensive(self, resume_text, jd_text):
        found_skills = [s for s in self.skill_bank if s in resume_text.lower()]
        jd_skills = [s for s in self.skill_bank if s in jd_text.lower()]
        missing = [s for s in jd_skills if s not in resume_text.lower()]
        return 0, found_skills, missing

    def calculate_detailed_scores(self, text, missing_skills):
        """Calculates scores specifically for your new report.html"""
        # 1. Keyword Score (Match)
        keyword_score = max(30, 100 - (len(missing_skills) * 15))
        
        # 2. Impact Score (Metric Density using Regex)
        metrics = re.findall(r'\d+%', text) # Finds percentages
        numbers = re.findall(r'\d+', text) # Finds raw numbers
        impact_score = min(100, max(20, (len(metrics) * 20) + (len(numbers) * 2)))
        
        # 3. Weighted Total
        total_score = int((keyword_score * 0.7) + (impact_score * 0.3))
        
        return total_score, keyword_score, impact_score