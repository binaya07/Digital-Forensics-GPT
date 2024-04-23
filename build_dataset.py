from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import pdfplumber
import os
import pandas as pd
import json

def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:  # Check if text was extracted successfully
                text += page_text
    return text

def split_text(text, chunk_size=10000):
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

def get_last_processed_filename(checkpoint_path):
    try:
        with open(checkpoint_path, 'r') as file:
            last_processed = file.read().strip()
        return last_processed
    except FileNotFoundError:
        return None

def update_checkpoint(checkpoint_path, filename):
    with open(checkpoint_path, 'w') as file:
        file.write(filename)
 
def process_pdfs_in_directory(directory_path, checkpoint_path='checkpoint.txt'):
    browser = webdriver.Firefox()
    browser.get('https://chat.openai.com/')

    files = [f for f in os.listdir(directory_path) if f.endswith(".pdf")]
    files.sort()  # Sort files in ascending order
    
    last_processed = get_last_processed_filename(checkpoint_path)
    start_processing = False if last_processed else True
    
    for filename in files:
        if start_processing or filename == last_processed:
            start_processing = True
            pdf_path = os.path.join(directory_path, filename)
            text = extract_text_from_pdf(pdf_path)
            if text:
                chunks = split_text(text)
                print(f"{len(chunks)} chunks extracted from {filename}")
                i = 1
                for chunk in chunks:
                  print(f"Processing chunk {i} / {len(chunks)} for file {filename}...")
                  qa_str = generate_qa_from_chatgpt(browser, chunk)
                  qa_data = process_qa_data(qa_str, filename)
                  if qa_data:
                    save_to_file(qa_data)
                  i += 1
            else:
                print(f"No text extracted from {filename}")
            update_checkpoint(checkpoint_path, filename)

def process_qa_data(qa_json_str, filename):
    """Parse JSON string, append filename to each entry."""
    try:
      qa_data = json.loads(qa_json_str)
      for entry in qa_data:
        entry['filename'] = filename  # Append the filename to each QA pair
      return qa_data
    except json.JSONDecodeError:
      print("Failed to decode JSON")
      return []

def save_to_file(qa_data, filename='QA_Data.csv', save_path=''):
    """Save QA data to an CSV file."""
    full_path = os.path.join(save_path, filename)
    df = pd.DataFrame(qa_data)
    if os.path.exists(full_path):
        # Append without headers if the file already exists
        df.to_csv(full_path, mode='a', index=False, header=False)
    else:
        # Write with headers if the file does not exist
        df.to_csv(full_path, index=False)

def escape_javascript_string(s):
    # Replace backslashes first
    s = s.replace("\\", "\\\\")
    # Escape single quotes
    s = s.replace("'", "\\'")
    # Escape double quotes
    s = s.replace('"', '\\"')
    # Escape newlines
    s = s.replace("\n", "\\n")
    return s

def generate_qa_from_chatgpt(browser, context):
  # Find the element by its ID and input text into it
  # input_element.send_keys("Generate sample question answers to finetune a local large language model relevant to digital forensics. Give in JSON format.")
  
  instruction_prompt = """INSTRUCTION: Generate 5 detailed questions from research paper excerpts in digital forensics. Each question should:
    1. Show deep understanding of the content.
    2. Focus on specific methods, results, or hypotheses.
    3. Require analytical thought and facts.
    4. Be relevant to digital forensics.
    5. Vary in type (e.g., implications, flaws, applications).
    6. Include the paper's name or topic.
    Format the questions in JSON for use in fine-tuning an LLM. Use this format = [{"question":"q1", "answer":"a1"}, {"question":"q2", "answer":"a2"}]. Also do not format the output in code style, give it in json but as regular output."""

  prompt = instruction_prompt + " ========== CONTEXT:" + context
  # prompt = escape_javascript_string(prompt)

  # script = f"document.getElementById('prompt-textarea').value = '{prompt}';"
  # browser.execute_script(script)
  input_element = browser.find_element(By.ID, 'prompt-textarea')
  input_element.clear()
  input_element.send_keys(prompt)
  input_element.send_keys(Keys.ENTER)
  
  # Allow gpt to answer
  time.sleep(30)
  
  # Find the element with class 'agent-turn'
  agent_turn_elements = browser.find_elements(By.CLASS_NAME, 'agent-turn')
  last_agent_turn_element = agent_turn_elements[-1]
  # Find the <p> element within the 'agent-turn' element

  p_element = last_agent_turn_element.find_element(By.TAG_NAME, 'p')
  # Extract the text from the <p> element
  text = p_element.text
  # print("Text extracted:", text)
  # doi_url = browser.current_url
  # browser.quit()
  return text

# call_chatgpt('https://chat.openai.com/')

directory_path = 'data/papers'
process_pdfs_in_directory(directory_path)
