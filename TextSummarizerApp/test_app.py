import streamlit as st
import openai

def main():
    st.title("Virtual environment test")
    st.write("Streamlit is working properly!")
    
    # just check OpenAi library import
    st.success("OpenAI library is installed and imported successfulluy")
    
    if _name_ == "_main_":
        main() 