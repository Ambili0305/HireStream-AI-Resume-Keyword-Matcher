import pdfplumber
import re
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Download the list of stopwords (only needs to be done once)
nltk.download('stopwords')
STOPWORDS = set(stopwords.words('english'))

def extract_text_from_pdf(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        text = ""
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text() + " "
    return text

# --- NEW: Function to clean the text ---
def clean_text(text):
    # 1. Convert to lowercase
    text = text.lower()
    # 2. Remove special characters and numbers
    text = re.sub(r'[^a-z\s]', '', text)
    # 3. Split into words and remove stopwords
    words = text.split()
    cleaned_words = [w for w in words if w not in STOPWORDS]
    # 4. Join back into a single string
    return " ".join(cleaned_words)

def calculate_score(resume_text, job_description):
    # Clean both inputs before comparing
    cleaned_resume = clean_text(resume_text)
    cleaned_jd = clean_text(job_description)
    
    content = [cleaned_resume, cleaned_jd]
    cv = TfidfVectorizer()
    matrix = cv.fit_transform(content)
    similarity_matrix = cosine_similarity(matrix)
    match_percentage = similarity_matrix[0][1] * 100
    return round(match_percentage, 2)

# --- TEST ---
path_to_pdf = 'sample_resumes/Ambili M cv.pdf' 

try:
    raw_resume = extract_text_from_pdf(path_to_pdf)
    job_desc = "Looking for a Python developer with NLP and SQL skills."

    score = calculate_score(raw_resume, job_desc)
    print(f"Cleaned Match Score: {score}%")
except Exception as e:
    print(f"Error: {e}")