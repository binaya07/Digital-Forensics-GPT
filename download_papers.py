import requests
import pandas as pd
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import os
import csv
from curl_cffi import requests as curl_req
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

def download_pdf_content(url):
  """Downloads the content of a PDF from a URL
  Args:
      url (str): The URL of the PDF
  Returns:
      bytes: The PDF content in bytes (if successful), otherwise None
  """
  response = curl_req.get(url, impersonate="chrome110")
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

def get_doi_url(title):
  browser = webdriver.Firefox()
  browser.get('https://sci-hub.hkvisa.net/')
  elem = browser.find_element(By.NAME, 'request')  # Find the search box
  elem.send_keys(title + Keys.RETURN)
  time.sleep(5)
  doi_url = browser.current_url
  browser.quit()
  return doi_url

def download_from_sd(url):
  browser = webdriver.Firefox()
  browser.get(url)
  # elem.send_keys(title + Keys.RETURN)
  time.sleep(5)
  # doi_url = browser.current_url
  # browser.quit()
  # return doi_url

def save_pdf_content(pdf_content, name, max_filename_length=230):
  if pdf_content:
    name = name.replace('\\', '').replace('?', '').replace(':', '').replace('/', '')
    if len(name) > max_filename_length:
      name = name[:max_filename_length] 
    name = name + '.pdf'
    path = os.path.join('data/', name) 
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
  data = pd.read_excel(csv_file)
  start = 0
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

    if full_text_url and full_text_url != 'nan' and 'sciencedirect.com' in full_text_url:
      # pdf_content = download_pdf_content_from_sd(full_text_url)
      pdf_content = download_from_sd(full_text_url)

    # doi_url = get_doi_url(title)
    # if full_text_url and full_text_url != 'nan' and 'scholar.google.com' in full_text_url:
    #   pdf_content = None
    # elif full_text_url and full_text_url != 'nan' and 'sciencedirect.com' not in full_text_url and 'researchgate.net' not in full_text_url:
    #   # Download PDF content directly
    #   pdf_content = download_pdf_content(full_text_url)
    # else:
    #   # Handle ScienceDirect URL (using Sci-Hub)
    #   scihub_url = f"https://sci-hub.hkvisa.net/{full_text_url}"
    # if doi_url:
    #   pdf_source = scihub_parser(doi_url)
    #   if pdf_source: 
    #     if "http" not in pdf_source:
    #       pdf_source = "https:" + pdf_source
    #     pdf_content = download_pdf_content(pdf_source)
    
    is_saved = save_pdf_content(pdf_content, title)
    if not is_saved:
      with open(failed_titles_file, 'a', newline='') as f:  # Open in append mode
        writer = csv.writer(f)
        writer.writerow([title, full_text_url])

# process_csv('list of papers.xlsx', 'failed_titles_2.csv')
# download_pdf_content_from_sd("https://www.sciencedirect.com/science/article/pii/S2666281721002432")
download_from_sd('https://chat.openai.com/')
