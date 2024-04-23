from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

browser = webdriver.Firefox()
browser.get('https://sci-hub.hkvisa.net/')

elem = browser.find_element(By.NAME, 'request')  # Find the search box
elem.send_keys('Classifying suspicious content in tor darknet through Semantic Attention Keypoint Filtering' + Keys.RETURN)

time.sleep(5)
print(browser.current_url)

browser.quit()
