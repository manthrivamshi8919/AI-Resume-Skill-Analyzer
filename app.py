import streamlit as st
import re
import matplotlib.pyplot as plt
import numpy as np
from PyPDF2 import PdfReader
from docx import Document
from skills import ALL_SKILLS

# Function to extract text from PDF
def extract_pdf_text(pdf_file):
    text = ""
    pdf_reader = PdfReader(pdf_file)
    for page in pdf_reader.pages:
        text += page.extract_text()
    return text

# Function to extract text from DOCX
def extract_docx_text(docx_file):
    doc = Document(docx_file)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text

# Function to create matplotlib charts
def create_skills_chart(skills_found):
    # Create figure with subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Data for charts
    categories = list(skills_found.keys())
    skill_counts = [len(skills) for skills in skills_found.values()]
    
    # Pie chart
    colors = ['#FF9999', '#66B2FF', '#99FF99', '#FFCC99', '#FF99CC']
    ax1.pie(skill_counts, labels=categories, autopct='%1.1f%%', colors=colors[:len(categories)])
    ax1.set_title('Skills Distribution by Category', fontsize=14, fontweight='bold')
    
    # Bar chart
    bars = ax2.bar(categories, skill_counts, color=colors[:len(categories)])
    ax2.set_title('Number of Skills per Category', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Categories', fontsize=12)
    ax2.set_ylabel('Number of Skills', fontsize=12)
    ax2.tick_params(axis='x', rotation=45)
    
    # Add value labels on bars
    for bar, count in zip(bars, skill_counts):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                str(count), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    return fig

# Function to create skills radar chart
def create_radar_chart(skills_found):
    # Prepare data for all categories (including empty ones)
    all_categories = ['Programming', 'Web Development', 'AI / Machine Learning', 'Cloud', 'Database']
    skill_counts = []
    
    for category in all_categories:
        if category in skills_found:
            skill_counts.append(len(skills_found[category]))
        else:
            skill_counts.append(0)
    
    # Create radar chart
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))
    
    # Convert to angles
    angles = np.linspace(0, 2 * np.pi, len(all_categories), endpoint=False).tolist()
    skill_counts += skill_counts[:1]  # Complete the circle
    angles += angles[:1]
    
    # Plot
    ax.plot(angles, skill_counts, 'o-', linewidth=2, color='#1f77b4')
    ax.fill(angles, skill_counts, alpha=0.25, color='#1f77b4')
    
    # Labels
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(all_categories)
    ax.set_ylim(0, max(skill_counts) + 2 if max(skill_counts) > 0 else 5)
    ax.set_title('Skills Radar Chart', fontsize=16, fontweight='bold', pad=20)
    ax.grid(True)
    
    return fig

# Function to analyze skills
def analyze_skills(resume_text):
    # Convert to lowercase
    text = resume_text.lower()
    
    found_skills = {}
    
    # Check each category
    for category, skills in ALL_SKILLS.items():
        category_skills = []
        
        # Check each skill in the category
        for skill in skills:
            # Use word boundaries to match whole words
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text):
                category_skills.append(skill)
        
        # Only add category if skills found
        if category_skills:
            found_skills[category] = category_skills
    
    return found_skills

# Main app
def main():
    st.title("🤖 AI Resume Skill Analyzer")
    st.write("Upload your resume or paste text to find technical skills")
    
    # Input options
    option = st.radio("Choose input method:", ["Upload File", "Paste Text"])
    
    resume_text = ""
    
    if option == "Upload File":
        uploaded_file = st.file_uploader("Upload resume (PDF or DOCX)", type=['pdf', 'docx'])
        
        if uploaded_file is not None:
            try:
                if uploaded_file.type == "application/pdf":
                    resume_text = extract_pdf_text(uploaded_file)
                else:
                    resume_text = extract_docx_text(uploaded_file)
                
                st.success("File uploaded successfully!")
                st.text_area("Extracted Text:", resume_text, height=200)
            except Exception as e:
                st.error(f"Error reading file: {e}")
    
    else:
        resume_text = st.text_area("Paste your resume text:", height=300)
    
    # Analyze button
    if st.button("Analyze Skills", type="primary"):
        if resume_text:
            with st.spinner("Analyzing..."):
                skills_found = analyze_skills(resume_text)
                
                if skills_found:
                    st.success("Skills found!")
                    
                    # Show results
                    total_skills = sum(len(skills) for skills in skills_found.values())
                    st.metric("Total Skills Found", total_skills)
                    
                    # Display by category
                    for category, skills in skills_found.items():
                        st.subheader(f"📂 {category} ({len(skills)} skills)")
                        
                        # Display skills in columns
                        cols = st.columns(3)
                        for i, skill in enumerate(skills):
                            with cols[i % 3]:
                                st.write(f"• {skill}")
                    
                    # Create matplotlib charts
                    st.subheader("📊 Skills Analysis Charts")
                    
                    # Create and display pie and bar charts
                    fig1 = create_skills_chart(skills_found)
                    st.pyplot(fig1)
                    
                    # Create and display radar chart
                    fig2 = create_radar_chart(skills_found)
                    st.pyplot(fig2)
                    
                    # Keep the simple streamlit chart as backup
                    st.subheader("📈 Simple Bar Chart")
                    chart_data = {
                        "Category": list(skills_found.keys()),
                        "Count": [len(skills) for skills in skills_found.values()]
                    }
                    st.bar_chart(chart_data)
                    
                    # Download results
                    results_text = "Resume Skill Analysis Results\n"
                    results_text += "=" * 30 + "\n\n"
                    
                    for category, skills in skills_found.items():
                        results_text += f"{category}:\n"
                        for skill in skills:
                            results_text += f"  - {skill}\n"
                        results_text += "\n"
                    
                    st.download_button(
                        "Download Results",
                        results_text,
                        "skills_analysis.txt",
                        "text/plain"
                    )
                    
                else:
                    st.warning("No technical skills found in the resume")
        else:
            st.warning("Please provide resume text first")

if __name__ == "__main__":
    main()
