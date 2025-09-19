import os
from typing import List, Union, Tuple
import PyPDF2
import faiss
import numpy as np
import gradio as gr
from sentence_transformers import SentenceTransformer
import google.generativeai as genai

# ========== CONFIGURATION ==========
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("No API key found. Please set GEMINI_API_KEY as an environment variable.")

genai.configure(api_key=api_key)
embed_model = SentenceTransformer("all-MiniLM-L6-v2")


# ========== PDF CHUNKING ==========
def load_pdf(pdf_path: str, chunk_size: int = 500) -> List[str]:
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_path)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "
        if not text.strip():
            return []
        words = text.split()
        return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
    except Exception as e:
        print(f"Error loading PDF: {str(e)}")
        return []


# ========== FAISS INDEXING ==========
def build_faiss_index(chunks: List[str]) -> Tuple[faiss.IndexFlatL2, List[str]]:
    embeddings = embed_model.encode(chunks, show_progress_bar=True)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings))
    return index, chunks


# ========== GEMINI QUERY LOGIC ==========
def query_pdf_index(
    query: str,
    index: faiss.IndexFlatL2,
    chunks: List[str],
    distance_threshold: float = 1.0,
    top_k: int = 3
) -> str:
    try:
        query_vec = embed_model.encode([query])
        distances, indices = index.search(np.array(query_vec), k=top_k)
        retrieved_chunks = " ".join([chunks[i] for i in indices[0]])

        if distances[0][0] > distance_threshold:
            return "I'm sorry, but the answer to your question doesn't appear to be within the provided PDF."

        # Updated, High-Quality Prompt (150+ words)
        prompt = f"""
You are a highly reliable assistant designed to extract and explain content strictly based on the given document. 
Using only the content provided in the context below, generate an informative and accurate answer to the user's question. 
Avoid making assumptions, and do not include any information that is not clearly supported by the content. 
If the answer cannot be determined from the document, respond with: "I'm sorry, but the answer to your question doesn't appear to be within the provided PDF."

Document Content:
{retrieved_chunks}

Question:
{query}

Answer:
"""
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        return f"An error occurred while generating a response: {str(e)}"


# ========== INDEX BUILDER ==========
def build_index_from_pdf(pdf_file: Union[str, "File"]) -> Tuple[str, faiss.IndexFlatL2, List[str]]:
    pdf_path = pdf_file if isinstance(pdf_file, str) else pdf_file.name
    chunks = load_pdf(pdf_path)
    if not chunks:
        return "No text could be extracted from the PDF.", None, []
    index, chunks = build_faiss_index(chunks)
    return f"PDF loaded successfully with {len(chunks)} content chunks.", index, chunks


# ========== GRADIO UI ==========
def gradio_interface():
    with gr.Blocks() as demo:
        gr.Markdown("# PDF Knowledge Assistant")

        index_state = gr.State()
        chunks_state = gr.State()

        with gr.Row():
            with gr.Column(scale=1):
                pdf_input = gr.File(label="Upload your PDF", type="filepath")
                load_btn = gr.Button("Load PDF")
                status = gr.Textbox(label="Status", lines=2)

            with gr.Column(scale=2):
                query = gr.Textbox(label="Ask a Question", placeholder="Type your question based on the PDF...", lines=4)
                answer = gr.Textbox(label="Answer", lines=8, max_lines=20)
                ask_btn = gr.Button("Ask")

        def load_pdf_and_build_index(pdf_file):
            status_msg, index, chunks = build_index_from_pdf(pdf_file)
            return status_msg, index, chunks

        def answer_query(query_text, index, chunks):
            if not index or not chunks:
                return "Please upload and load a PDF before asking questions."
            return query_pdf_index(query_text, index, chunks)

        load_btn.click(fn=load_pdf_and_build_index, inputs=pdf_input, outputs=[status, index_state, chunks_state])
        ask_btn.click(fn=answer_query, inputs=[query, index_state, chunks_state], outputs=answer)

    return demo


# ========== RUN APP ==========
if __name__ == "__main__":
    gradio_interface().launch()






# import os
# from typing import List, Union, Tuple
# import PyPDF2
# import faiss
# import numpy as np
# import gradio as gr
# from sentence_transformers import SentenceTransformer
# import google.generativeai as genai

# # ========== CONFIG ==========
# api_key = os.getenv("GEMINI_API_KEY")
# if not api_key:
#     raise ValueError(" No API key found. Please set GEMINI_API_KEY as an environment variable.")

# genai.configure(api_key=api_key)

# # Load embedding model once
# embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# def load_pdf(pdf_path: str, chunk_size: int = 500) -> List[str]:
#     """
#     Extracts text from PDF and splits into chunks of approximately `chunk_size` words.
#     Returns list of text chunks.
#     """
#     try:
#         pdf_reader = PyPDF2.PdfReader(pdf_path)
#         text = ""
#         for page in pdf_reader.pages:
#             page_text = page.extract_text()
#             if page_text:
#                 text += page_text + " "
#         if not text.strip():
#             return []
#         words = text.split()
#         return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
#     except Exception as e:
#         print(f"Error in load_pdf: {str(e)}")
#         return []

# def build_faiss_index(chunks: List[str]) -> Tuple[faiss.IndexFlatL2, List[str]]:
#     """
#     Builds a FAISS index from list of text chunks and returns the index and chunks.
#     """
#     embeddings = embed_model.encode(chunks, show_progress_bar=True)
#     dimension = embeddings.shape[1]
#     index = faiss.IndexFlatL2(dimension)
#     index.add(np.array(embeddings))
#     return index, chunks

# def query_pdf_index(
#     query: str, 
#     index: faiss.IndexFlatL2, 
#     chunks: List[str], 
#     distance_threshold: float = 1.0, 
#     top_k: int = 3
# ) -> str:
#     """
#     Searches the FAISS index for top_k chunks related to the query.
#     Returns an answer from Gemini AI using the retrieved document context.
#     Returns "I don’t know." if query is out of scope.
#     """
#     try:
#         query_vec = embed_model.encode([query])
#         distances, indices = index.search(np.array(query_vec), k=top_k)
#         retrieved_chunks = " ".join([chunks[i] for i in indices[0]])
        
#         # If closest chunk is too far, consider query out of scope
#         if distances[0][0] > distance_threshold:
#             return "I don’t know. This is outside the document scope."
        
#         # Construct prompt for Gemini AI
#         prompt = f"""
#         You are a PDF knowledge bot.
#         Use ONLY the following document content to answer.
#         If the answer is not in the document, say "I don’t know".

#         Document:
#         {retrieved_chunks}

#         Question: {query}
#         Answer:
#         """
#         model = genai.GenerativeModel("gemini-1.5-flash")
#         response = model.generate_content(prompt)
#         return response.text.strip()
#     except Exception as e:
#         return f" Error generating response: {str(e)}"

# def build_index_from_pdf(pdf_file: Union[str, "File"]) -> Tuple[str, faiss.IndexFlatL2, List[str]]:
#     """
#     Loads and processes PDF file, builds FAISS index.
#     Returns status message, index, and chunks.
#     """
#     pdf_path = pdf_file if isinstance(pdf_file, str) else pdf_file.name
#     chunks = load_pdf(pdf_path)
#     if not chunks:
#         return " No text could be extracted from PDF.", None, []
#     index, chunks = build_faiss_index(chunks)
#     return f" PDF loaded with {len(chunks)} chunks. You can now ask questions!", index, chunks

# # ========== GRADIO UI ==========
# def gradio_interface():
#     with gr.Blocks() as demo:
#         gr.Markdown("##  PDF Knowledge Bot (Gemini + FAISS)")

#         with gr.Row():
#             with gr.Column(scale=1):
#                 pdf_input = gr.File(label="Upload PDF", type="filepath")
#                 load_btn = gr.Button("Load PDF")
#                 status = gr.Textbox(label="Status", lines=3)
            
#             with gr.Column(scale=2):
#                 query = gr.Textbox(label="Ask a Question", lines=4, max_lines=8, placeholder="Type your question here...")
#                 answer = gr.Textbox(label="Answer", lines=8, max_lines=30)
#                 ask_btn = gr.Button("Ask")

#         # Store index and chunks in Gradio's state
#         index_state = gr.State()
#         chunks_state = gr.State()

#         def load_pdf_and_build_index(pdf_file):
#             status_msg, index, chunks = build_index_from_pdf(pdf_file)
#             index_state.set(index)
#             chunks_state.set(chunks)
#             return status_msg
        
#         def answer_query(query_text):
#             idx = index_state.value
#             chks = chunks_state.value
#             if not idx or not chks:
#                 return " Please upload and load a PDF first."
#             return query_pdf_index(query_text, idx, chks)

#         load_btn.click(fn=load_pdf_and_build_index, inputs=pdf_input, outputs=status)
#         ask_btn.click(fn=answer_query, inputs=query, outputs=answer)

#     return demo

# if __name__ == "__main__":
#     demo_app = gradio_interface()
#     demo_app.launch()


# import os
# import PyPDF2
# import faiss
# import numpy as np
# import gradio as gr
# from sentence_transformers import SentenceTransformer
# import google.generativeai as genai

# # ========== CONFIG ==========
# api_key = os.getenv("GEMINI_API_KEY")
# if not api_key:
#     raise ValueError(" No API key found. Please set GEMINI_API_KEY as an environment variable.")

# genai.configure(api_key=api_key)
# embed_model = SentenceTransformer("all-MiniLM-L6-v2")  # Embedding model

# # Globals
# chunks, index = [], None

# # ========== STEP 1: Load and Chunk PDF ==========
# def load_pdf(pdf_path, chunk_size=500):
#     try:
#         pdf_reader = PyPDF2.PdfReader(pdf_path)
#         text = ""
#         for page in pdf_reader.pages:
#             if page.extract_text():
#                 text += page.extract_text() + " "
#         if not text.strip():
#             return []
#         words = text.split()
#         return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
#     except Exception as e:
#         print("Error in load_pdf:", str(e))
#         return []

# # ========== STEP 2: Build Knowledge Base ==========
# def build_index(pdf_file):
#     global chunks, index
#     try:
#         pdf_path = pdf_file if isinstance(pdf_file, str) else pdf_file.name
#         chunks = load_pdf(pdf_path)
#         if not chunks:
#             return " No text could be extracted from PDF."
        
#         embeddings = embed_model.encode(chunks, show_progress_bar=True)
#         dimension = embeddings.shape[1]
#         index = faiss.IndexFlatL2(dimension)
#         index.add(np.array(embeddings))
#         return f" PDF loaded with {len(chunks)} chunks. You can now ask questions!"
#     except Exception as e:
#         return f" Error while building index: {str(e)}"

# # ========== STEP 3: Search + Gemini Answer ==========
# def chatbot_response(query):
#     global chunks, index
#     if not index or not chunks:
#         return " Please upload and load a PDF first."
    
#     try:
#         query_vec = embed_model.encode([query])
#         distances, indices = index.search(np.array(query_vec), k=3)
#         retrieved_chunks = " ".join([chunks[i] for i in indices[0]])
        
#         if distances[0][0] > 1.0:
#             return "I don't know. This is outside the document scope."
        
#         prompt = f"""
#         You are a PDF knowledge bot.
#         Use ONLY the following document content to answer.
#         If the answer is not in the document, say "I don't know".

#         Document:
#         {retrieved_chunks}

#         Question: {query}
#         Answer:
#         """
        
#         response = genai.GenerativeModel("gemini-1.5-flash").generate_content(prompt)
#         return response.text.strip()
#     except Exception as e:
#         return f" Error generating response: {str(e)}"

# # ========== STEP 4: Gradio UI ==========
# with gr.Blocks() as demo:
#     gr.Markdown("##  PDF Knowledge Bot (Gemini + FAISS)")
    
#     with gr.Row():
#         with gr.Column(scale=1):
#             pdf_input = gr.File(label="Upload PDF", type="filepath")
#             load_btn = gr.Button("Load PDF")
#             status = gr.Textbox(label="Status", lines=3)
        
#         with gr.Column(scale=2):
#             query = gr.Textbox(label="Ask a Question" , lines=4, max_lines=8, placeholder="Type your question here...")
#             answer = gr.Textbox(label="Answer", lines=8, max_lines=30)
#             ask_btn = gr.Button("Ask")

#     load_btn.click(fn=build_index, inputs=pdf_input, outputs=status)
#     ask_btn.click(fn=chatbot_response, inputs=query, outputs=answer)

# # Run app
# if __name__ == "__main__":
#     demo.launch()
