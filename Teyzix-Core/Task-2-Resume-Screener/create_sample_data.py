import fitz  # PyMuPDF
import os

os.makedirs("sample_data/resumes", exist_ok=True)
os.makedirs("sample_data/job_descriptions", exist_ok=True)

# Sample resumes data
resumes = [
    {
        "filename": "sample_data/resumes/alice_chen.pdf",
        "content": """Alice Chen
Email: alice.chen@email.com | Phone: +1-555-0101
LinkedIn: linkedin.com/in/alicechen | GitHub: github.com/alicechen

SKILLS
Python, Machine Learning, TensorFlow, PyTorch, NLP, Scikit-learn,
SQL, Docker, Git, REST APIs, Pandas, NumPy, Transformers, BERT

EDUCATION
MS Artificial Intelligence — Stanford University, 2022
BS Computer Science — UC Berkeley, 2020

WORK EXPERIENCE
Machine Learning Engineer — DataCorp Inc. (2022 - Present, 2 years)
- Built NLP pipeline processing 1M+ documents daily
- Deployed BERT-based text classification model (94% accuracy)
- Reduced inference time by 40% using model quantization

AI Research Intern — TechLabs (2021, 6 months)
- Implemented transformer models for sentiment analysis
- Published internal research paper on few-shot learning

PROJECTS
Resume Screening Tool — Python, Transformers, FAISS
Sentiment Analysis API — FastAPI, BERT, Docker
Image Classification System — PyTorch, ResNet, OpenCV

CERTIFICATIONS
AWS Machine Learning Specialty
Google Professional ML Engineer
TensorFlow Developer Certificate"""
    },
    {
        "filename": "sample_data/resumes/bob_smith.pdf",
        "content": """Bob Smith
Email: bob.smith@email.com | Phone: +1-555-0102

SKILLS
Java, Spring Boot, REST APIs, MySQL, PostgreSQL, Git,
Docker, Kubernetes, Microservices, Redis, Maven

EDUCATION
BS Software Engineering — University of Michigan, 2019

WORK EXPERIENCE
Backend Developer — TechStart Solutions (2019 - Present, 4 years)
- Built microservices handling 50K requests/day
- Designed REST APIs for mobile applications
- Optimized database queries reducing load time by 60%

Junior Developer — WebAgency (2018, 1 year internship)
- Developed REST APIs using Spring Boot
- Maintained MySQL databases

PROJECTS
E-commerce Platform — Java, Spring Boot, MySQL
API Gateway — Kubernetes, Docker, Redis

CERTIFICATIONS
Oracle Java SE 11 Developer
AWS Solutions Architect Associate"""
    },
    {
        "filename": "sample_data/resumes/sara_ali.pdf",
        "content": """Sara Ali
Email: sara.ali@email.com | Phone: +1-555-0103
GitHub: github.com/saraali

SKILLS
Python, Deep Learning, PyTorch, Computer Vision, OpenCV,
Scikit-learn, TensorFlow, FAISS, Hugging Face, NLP, SQL, Git

EDUCATION
MS Artificial Intelligence — Carnegie Mellon University, 2023
BS Computer Engineering — University of Toronto, 2021

WORK EXPERIENCE
AI Research Intern — VisionAI Labs (2022 - 2023, 1 year)
- Developed object detection models using YOLOv8
- Built face recognition system with 98% accuracy
- Implemented FAISS vector search for image retrieval

Research Assistant — CMU AI Lab (2022, 6 months)
- Assisted in NLP research on multilingual models
- Implemented RAG pipelines using LangChain

PROJECTS
Object Detection System — YOLOv8, OpenCV, Python
Face Recognition App — DeepFace, FAISS, FastAPI
Multilingual NLP Tool — Transformers, Hugging Face

CERTIFICATIONS
Google ML Certificate
Azure AI Fundamentals
DeepLearning.AI Deep Learning Specialization"""
    },
    {
        "filename": "sample_data/resumes/omar_khan.pdf",
        "content": """Omar Khan
Email: omar.khan@email.com | Phone: +1-555-0104

SKILLS
Python, Data Analysis, Pandas, NumPy, Matplotlib, SQL,
Power BI, Excel, Scikit-learn, Tableau, Statistics

EDUCATION
BS Data Science — University of Texas, 2021

WORK EXPERIENCE
Data Analyst — Analytics Corp (2021 - Present, 2.5 years)
- Analyzed datasets of 500K+ records for business insights
- Built Power BI dashboards for executive reporting
- Developed predictive models using Scikit-learn

Data Science Intern — StartupXYZ (2020, 6 months)
- Cleaned and processed large datasets
- Created visualizations using Matplotlib and Tableau

PROJECTS
Sales Prediction Model — Scikit-learn, Pandas
Customer Segmentation — K-Means, Python
Business Intelligence Dashboard — Power BI, SQL

CERTIFICATIONS
Microsoft Power BI Data Analyst
IBM Data Science Professional Certificate"""
    }
]

# Create resume PDFs
for resume in resumes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), resume["content"], fontsize=10)
    doc.save(resume["filename"])
    print(f"✅ Created: {resume['filename']}")

# Create sample job description
jd_content = """Job Title: Machine Learning Engineer

Company: TechCorp AI Division

About the Role:
We are looking for a skilled Machine Learning Engineer to join our AI team.
You will build and deploy ML models, work with NLP pipelines, and develop
AI-powered products used by millions of users.

Required Skills:
- Python (3+ years)
- Machine Learning (Scikit-learn, TensorFlow or PyTorch)
- Natural Language Processing (NLP)
- Deep Learning
- SQL and data manipulation
- Git and version control
- REST API development

Preferred Skills:
- Transformers and Hugging Face
- FAISS or vector databases
- Docker and deployment
- Cloud platforms (AWS or Azure)

Experience Required:
2+ years of hands-on ML engineering experience

Education:
Bachelor's or Master's degree in Computer Science, AI, or related field

Key Responsibilities:
- Design and implement ML models for production
- Build NLP pipelines for text processing
- Optimize model performance and inference speed
- Collaborate with product teams to deploy AI features
- Document models and maintain code quality

Certifications (Preferred):
AWS ML Specialty or Google ML Engineer certification
"""

jd_path = "sample_data/job_descriptions/ml_engineer_jd.txt"
with open(jd_path, "w") as f:
    f.write(jd_content)
print(f"✅ Created: {jd_path}")

print("\n✅ All sample data created successfully!")
print("📁 4 resumes in sample_data/resumes/")
print("📁 1 job description in sample_data/job_descriptions/")