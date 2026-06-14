import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import fitz
import os

# -------------------------
# Page Configuration
# -------------------------
st.set_page_config(
    page_title="Research Article Insight Extractor",
    layout="wide"
)

# -------------------------
# Load API Key
# -------------------------
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)

# -------------------------
# UI Styling
# -------------------------
st.markdown("""
<style>

.block-container {
    max-width: 1000px;
    padding-top: 2rem;
}

.main-title {
    font-size: 2.2rem;
    font-weight: 600;
    margin-bottom: 0.2rem;
}

.subtitle {
    color: gray;
    margin-bottom: 2rem;
}

.section-heading {
    font-size: 1.2rem;
    font-weight: 600;
    margin-top: 2rem;
    margin-bottom: 0.7rem;
}

.summary-box {
    background-color: #f3f4f6;
    color: #111827;
    padding: 1rem;
    border-radius: 10px;
    line-height: 1.8;
    border: 1px solid #d1d5db;
}

</style>
""", unsafe_allow_html=True)

# -------------------------
# Header
# -------------------------
st.markdown(
    '<div class="main-title">'
    'Research Article Insight Extractor'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Upload a research paper and extract meaningful insights.'
    '</div>',
    unsafe_allow_html=True
)

# -------------------------
# Upload PDF
# -------------------------
uploaded_file = st.file_uploader(
    "Upload Research Paper (PDF)",
    type=["pdf"]
)

if uploaded_file is not None:

    st.success("Research paper uploaded successfully.")

    # -------------------------
    # Extract PDF Text
    # -------------------------
    document = fitz.open(
        stream=uploaded_file.read(),
        filetype="pdf"
    )

    all_text = ""

    for page_number in range(len(document)):
        page = document[page_number]
        all_text += page.get_text()

# Limit text size to avoid token overflow
    all_text = all_text[:12000]

    # -------------------------
    # Generate Summary
    # -------------------------
    if st.button("Generate Summary"):

        with st.spinner("Generating summary..."):

            summary_prompt = f"""
            You are a scientific research assistant.

            Read the research paper and summarize ONLY in this format:

            Background:
            Methods:
            Results:
            Conclusion:

            Keep the explanation concise and easy to understand.

            Research Paper:
            {all_text}
            """

            try:

                response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {
                        "role": "user",
                        "content": summary_prompt
                    }
                ],
                temperature=0,
                max_tokens=700
            )

                summary = response.choices[0].message.content

                st.markdown(
                    '<div class="section-heading">Summary</div>',
                    unsafe_allow_html=True
                )

                st.markdown(
                    f'<div class="summary-box">{summary}</div>',
                    unsafe_allow_html=True
                )

            except Exception as e:
                st.error(f"Error: {str(e)}")

    # -------------------------
    # Ask Questions
    # -------------------------
    st.markdown(
        '<div class="section-heading">'
        'Ask About the Research Paper'
        '</div>',
        unsafe_allow_html=True
    )

    user_question = st.text_input(
        "Enter your question"
    )

    if st.button("Get Answer"):

        if user_question.strip() == "":
            st.warning("Please enter a question.")

        else:

            with st.spinner("Searching for answer..."):

                question_prompt = f"""
                You are a strict research paper assistant.

                IMPORTANT RULES:

                1. Answer ONLY using information explicitly present in the uploaded PDF.

                2. Do NOT use outside knowledge.

                3. If the answer is not directly available in the PDF OR the question is unrelated to the PDF, respond with EXACTLY:

                Not from the PDF

                4. Do not explain why.

                5. Do not guess.

                Research Paper Content:
                {all_text}

                Question:
                {user_question}
                """

                try:

                    response = client.chat.completions.create(
                        model="llama-3.1-8b-instant",
                        messages=[
                            {
                                "role": "user",
                                "content": question_prompt
                            }
                        ]
                    )

                    answer = response.choices[0].message.content

                    st.markdown(
                        '<div class="section-heading">Answer</div>',
                        unsafe_allow_html=True
                    )

                    st.info(answer)

                except Exception:
                    st.error(
                        "Unable to generate answer. Please try again."
                    )