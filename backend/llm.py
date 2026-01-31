import os
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()

def generate_quiz_llm(article_title, article_text):
    """
    Uses LangChain and Gemini to process article text into a 
    structured quiz and summary.
    """
    
    # 1. Initialize the Model
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.7,
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )

    # 2. Define the Prompt
    prompt_template = """
    You are an expert educational content creator. Based on the Wikipedia article text provided below about "{title}", generate a comprehensive study pack.

    Your output MUST be a single, valid JSON object with the following keys:
    - "summary": A concise 2-3 sentence overview of the subject.
    - "key_entities": An object containing lists of "people", "organizations", and "locations" mentioned.
    - "quiz": A list of 5 to 8 questions. Each question must have:
        - "question": The question text.
        - "options": An array of 4 distinct choices (A, B, C, D).
        - "answer": The correct choice from the options (full text).
        - "difficulty": "easy", "medium", or "hard".
        - "explanation": A 1-sentence explanation of why the answer is correct.
    - "related_topics": A list of 3-5 related Wikipedia topic titles for further reading.

    ARTICLE TEXT:
    {article_text}

    Return ONLY the JSON object, with no additional text, markdown formatting, or code blocks.
    """

    prompt = ChatPromptTemplate.from_template(prompt_template)

    # 3. Create the Chain with String Parser
    parser = StrOutputParser()
    chain = prompt | llm | parser

    try:
        # 4. Execute
        response = chain.invoke({
            "title": article_title, 
            "article_text": article_text[:10000]
        })
        
        # Clean the response (remove markdown code blocks if present)
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        # Parse the JSON
        result = json.loads(response)
        return result

    except json.JSONDecodeError as e:
        print(f"JSON Parsing Error: {e}")
        print(f"Raw response: {response[:500]}")
        return {
            "summary": "Error parsing response.",
            "key_entities": {"people": [], "organizations": [], "locations": []},
            "quiz": [],
            "related_topics": []
        }
    except Exception as e:
        print(f"LLM Generation Error: {e}")
        import traceback
        traceback.print_exc()
        return {
            "summary": "Error generating summary.",
            "key_entities": {"people": [], "organizations": [], "locations": []},
            "quiz": [],
            "related_topics": []
        }

# --- Quick Test ---
if __name__ == "__main__":
    test_title = "Alan Turing"
    test_text = """Alan Turing was a British mathematician and logician who is widely considered 
    to be the father of theoretical computer science and artificial intelligence. During World War II, 
    Turing worked for the Government Code and Cypher School at Bletchley Park, Britain's codebreaking centre. 
    He devised techniques for breaking German ciphers, including the Enigma machine."""
    
    result = generate_quiz_llm(test_title, test_text)
    print(json.dumps(result, indent=2))