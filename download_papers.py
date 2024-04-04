import requests
import pandas as pd
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import os
import csv

def download_pdf_content(url):
  """Downloads the content of a PDF from a URL
  Args:
      url (str): The URL of the PDF
  Returns:
      bytes: The PDF content in bytes (if successful), otherwise None
  """
  response = requests.get(url, stream=False)
  # Check for successful response
  if response:
    # Ensure the content type is PDF
    print(response.headers.get('content-type'))
    print(response.status_code)
    if 'application/pdf' in response.headers.get('content-type'):
      return response.content
    else:
      print(f"URL: {url} - Not a PDF")
  else:
    print(f"URL: {url} - Download failed (status code: {response.status_code})")
  return None


def save_pdf_content(pdf_content, name, max_filename_length=230):
  if pdf_content:
    name = name.replace('\\', '').replace('?', '').replace(':', '').replace('/', '')
    if len(name) > max_filename_length:
      name = name[:max_filename_length] 
    name = name + '.pdf'
    path = os.path.join('data/papers', name) 
    with open(path, "wb") as f:
      f.write(pdf_content)
    return True
  return False

def scihub_parser(link):
  user_agent = UserAgent()
  headers = {'User-Agent': user_agent.random}  # Add user-agent header
  response = requests.get(link, headers=headers)
  if response.status_code == 200:
    soup = BeautifulSoup(response.content, 'html.parser')
    # Extract PDF source from Sci-Hub page
    embed_element = soup.find(id='pdf')
    if embed_element:
      pdf_source = embed_element.get('src')
      if pdf_source:
        return pdf_source
  return None
    
def process_csv(csv_file, failed_titles_file):
  """Processes a CSV file containing research paper details
  Args:
      csv_file (str): Path to the CSV file
  """  
  # Open CSV file
  data = pd.read_csv(csv_file)
  start = 498
  data =data[start:]
  for index, row in data.iterrows():    
    print("=================")
    print(str(index) + '/' + str(len(data) + start))
    print("=================")
    pdf_content = None
    title, full_text_url = row['Title'], str(row['FullTextURL'])
    # if full_text_url and full_text_url != 'nan' and 'arxiv.org' in full_text_url:
    #   full_text_url += '.pdf'
    # Check if full text URL is ScienceDirect
    if full_text_url and full_text_url != 'nan' and 'scholar.google.com' in full_text_url:
      pdf_content = None
    elif full_text_url and full_text_url != 'nan' and 'sciencedirect.com' not in full_text_url and 'researchgate.net' not in full_text_url:
      # Download PDF content directly
      pdf_content = download_pdf_content(full_text_url)
    else:
      # Handle ScienceDirect URL (using Sci-Hub)
      scihub_url = f"https://sci-hub.ru/{full_text_url}"
      pdf_source = scihub_parser(scihub_url)
      if pdf_source: 
        pdf_content = download_pdf_content(f"https://sci-hub.ru{pdf_source}")
    
    is_saved = save_pdf_content(pdf_content, title)
    if not is_saved:
      with open(failed_titles_file, 'a', newline='') as f:  # Open in append mode
        writer = csv.writer(f)
        writer.writerow([title, full_text_url])

process_csv('data/research_papers_urls/PoPCites di 2016 - 2021.csv', 'failed_titles.csv')
