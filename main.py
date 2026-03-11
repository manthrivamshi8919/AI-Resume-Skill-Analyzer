"""
AI Resume Skill Analyzer
Main module for analyzing technical skills from resume text.
"""

import re
from skills import SKILLS_DATABASE, get_categories


class ResumeSkillAnalyzer:
    """
    A class to analyze resume text and extract technical skills.
    """
    
    def __init__(self):
        """Initialize the analyzer with skills database."""
        self.skills_db = SKILLS_DATABASE
        self.categories = get_categories()
    
    def preprocess_text(self, text):
        """
        Preprocess the resume text by converting to lowercase and cleaning.
        
        Args:
            text (str): Raw resume text
            
        Returns:
            str: Preprocessed text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        
        return text
    
    def extract_skills(self, text):
        """
        Extract technical skills from the given text.
        
        Args:
            text (str): Preprocessed resume text
            
        Returns:
            dict: Dictionary with categories as keys and list of detected skills as values
        """
        detected_skills = {}
        
        # Initialize empty lists for each category
        for category in self.categories:
            detected_skills[category] = []
        
        # Check for each skill in each category
        for category, skills in self.skills_db.items():
            for skill in skills:
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(skill) + r'\b'
                if re.search(pattern, text):
                    detected_skills[category].append(skill)
        
        # Remove categories with no detected skills
        detected_skills = {k: v for k, v in detected_skills.items() if v}
        
        return detected_skills
    
    def analyze_resume(self, resume_text):
        """
        Analyze resume text and return detected skills by category.
        
        Args:
            resume_text (str): Raw resume text
            
        Returns:
            dict: Dictionary with categories and detected skills
        """
        # Preprocess the text
        processed_text = self.preprocess_text(resume_text)
        
        # Extract skills
        skills_found = self.extract_skills(processed_text)
        
        return skills_found
    
    def display_results(self, skills_found):
        """
        Display the analysis results in a formatted way.
        
        Args:
            skills_found (dict): Dictionary with categories and detected skills
        """
        print("\n" + "="*60)
        print("           AI RESUME SKILL ANALYZER RESULTS")
        print("="*60)
        
        if not skills_found:
            print("\nNo technical skills were detected in the resume.")
            return
        
        total_skills = sum(len(skills) for skills in skills_found.values())
        print(f"\nTotal Technical Skills Detected: {total_skills}")
        print("-"*60)
        
        for category, skills in skills_found.items():
            print(f"\n📂 {category.upper()} ({len(skills)} skills):")
            for i, skill in enumerate(skills, 1):
                print(f"   {i:2d}. {skill.title()}")
        
        print("\n" + "="*60)


def get_resume_input():
    """
    Get resume text from user input.
    
    Returns:
        str: Resume text
    """
    print("\n" + "="*60)
    print("        AI RESUME SKILL ANALYZER")
    print("="*60)
    print("\nPlease paste your resume text below.")
    print("Press Enter twice when you're done:")
    print("-"*60)
    
    lines = []
    while True:
        try:
            line = input()
            if line == "" and len(lines) > 0 and lines[-1] == "":
                break
            lines.append(line)
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            return None
    
    # Remove the last empty line and join
    if lines and lines[-1] == "":
        lines.pop()
    
    return "\n".join(lines)


def main():
    """
    Main function to run the AI Resume Skill Analyzer.
    """
    # Initialize the analyzer
    analyzer = ResumeSkillAnalyzer()
    
    # Get resume input from user
    resume_text = get_resume_input()
    
    if resume_text is None:
        return
    
    # Analyze the resume
    print("\n🔍 Analyzing resume for technical skills...")
    skills_found = analyzer.analyze_resume(resume_text)
    
    # Display results
    analyzer.display_results(skills_found)


if __name__ == "__main__":
    main()
