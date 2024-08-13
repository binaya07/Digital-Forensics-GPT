# LLM Survey WebApp

A webapp designed using Flask and Sqlite DB to help conduct survey of LLM responses. Models are integrated into the webapp and users can ask question and rate different answers provided by different model configurations.

## Setup

1. Install requirements.

`pip install -r requirements.txt`

2. Configure huggingface token.

`huggingface-cli login`

3. Configure vectorstore and finetuned model checkpoints.

4. Run the app.

`python app.py`


ForensicLLM Survey Structure

Overview
ForensicLLM is a specialized Large Language Model (LLM) designed specifically for digital forensics investigations. Built upon the LLaMA-3-8B model, ForensicLLM has been further refined using the Retrieval Augmented Fine Tuning (RAFT) technique. This specialized training incorporates a comprehensive corpus of digital forensic research papers from the FSI: Digital Investigation journal, enhancing its capability to answer technical and procedural forensics questions during investigations and research.
Survey Objective
This study aims to evaluate the effectiveness and practical applications of ForensicLLM in real-world digital forensics scenarios. Participants will engage with the LLM by asking investigative questions. The AI's responses will be generated using three distinct model configurations, allowing for a comprehensive assessment of its capabilities.
Participants will:
1.	Formulate and submit forensic-related queries to ForensicLLM.
2.	Review the responses provided by each of the three model configurations.
3.	Evaluate these responses based on critical factors such as usefulness, accuracy, relevance, and applicability to digital forensics investigations.
Pre-Questionnaire: User Demographics
1.	Country

-	Afghanistan, Albania, Algeria, Andorra, Angola, Antigua & Deps, Argentina, Armenia, Australia, Austria, Azerbaijan, Bahamas, Bahrain, Bangladesh, Barbados, Belarus, Belgium, Belize, Benin, Bhutan, Bolivia, Bosnia Herzegovina, Botswana, Brazil, Brunei, Bulgaria, Burkina Faso, Burundi, Cambodia, Cameroon, Canada, Cape Verde, Central African Rep, Chad, Chile, China, Colombia, Comoros, Congo, Congo {Democratic Rep}, Costa Rica, Croatia, Cuba, Cyprus, Czech Republic, Denmark, Djibouti, Dominica, Dominican Republic, East Timor, Ecuador, Egypt, El Salvador, Equatorial Guinea, Eritrea, Estonia, Ethiopia, Fiji, Finland, France, Gabon, Gambia, Georgia, Germany, Ghana, Greece, Grenada, Guatemala, Guinea, Guinea-Bissau, Guyana, Haiti, Honduras, Hungary, Iceland, India, Indonesia, Iran, Iraq, Ireland {Republic}, Israel, Italy, Ivory Coast, Jamaica, Japan, Jordan, Kazakhstan, Kenya, Kiribati, Korea North, Korea South, Kosovo, Kuwait, Kyrgyzstan, Laos, Latvia, Lebanon, Lesotho, Liberia, Libya, Liechtenstein, Lithuania, Luxembourg, Macedonia, Madagascar, Malawi, Malaysia, Maldives, Mali, Malta, Marshall Islands, Mauritania, Mauritius, Mexico, Micronesia, Moldova, Monaco, Mongolia, Montenegro, Morocco, Mozambique, Myanmar {Burma}, Namibia, Nauru, Nepal, Netherlands, New Zealand, Nicaragua, Niger, Nigeria, Norway, Oman, Pakistan, Palau, Panama, Papua New Guinea, Paraguay, Peru, Philippines, Poland, Portugal, Qatar, Romania, Russian Federation, Rwanda, St Kitts & Nevis, St Lucia, Saint Vincent & the Grenadines, Samoa, San Marino, Sao Tome & Principe, Saudi Arabia, Senegal, Serbia, Seychelles, Sierra Leone, Singapore, Slovakia, Slovenia, Solomon Islands, Somalia, South Africa, South Sudan, Spain, Sri Lanka, Sudan, Suriname, Swaziland, Sweden, Switzerland, Syria, Taiwan, Tajikistan, Tanzania, Thailand, Togo, Tonga, Trinidad & Tobago, Tunisia, Turkey, Turkmenistan, Tuvalu, Uganda, Ukraine, United Arab Emirates, United Kingdom, United States, Uruguay, Uzbekistan, Vanuatu, Vatican City, Venezuela, Vietnam, Yemen, Zambia, Zimbabwe, Other

2.	Primary Language

-	Afrikaans, Albanian, Arabic, Armenian, Basque, Bengali, Bulgarian, Catalan, Cambodian, Chinese (Mandarin), Croatian, Czech, Danish, Dutch, English, Estonian, Fiji, Finnish, French, Georgian, German, Greek, Gujarati, Hebrew, Hindi, Hungarian, Icelandic, Indonesian, Irish, Italian, Japanese, Javanese, Korean, Latin, Latvian, Lithuanian, Macedonian, Malay, Malayalam, Maltese, Maori, Marathi, Mongolian, Nepali, Norwegian, Persian, Polish, Portuguese, Punjabi, Quechua, Romanian, Russian, Samoan, Serbian, Slovak, Slovenian, Spanish, Swahili, Swedish, Tamil, Tatar, Telugu, Thai, Tibetan, Tonga, Turkish, Ukrainian, Urdu, Uzbek, Vietnamese, Welsh, Xhosa, Other


3.	Race
   - White
   - Black or African American
   - Asian
   - Hispanic or Latino
   - Native American or Alaska Native
   - Prefer not to disclose
   - Other (with text input for specification)
 
4.	 Gender
   - Male
   - Female
   - Non-binary
   - Prefer not to disclose
   - Prefer to self-describe (with text input for specification)
 
5.	 Age
   - Options from 18 to 90 (individual years)
   - 90+
 
6.	 Level of Education
   - High school diploma or equivalent
   - Some college
   - Associate's degree
   - Bachelor's degree
   - Master's degree
   - Doctorate
 
7.	 Employment Category
   - Federal government employee
   - State government employee
   - Local government employee (city, county, etc.)
   - Private, for profit
   - Private, non-profit
   - Contractor
   - Other (with text input for specification)
 
8.	 Occupation
   - Digital Forensic Examiner
   - Investigator
   - Prosecutor
   - Researcher
   - Other (with text input for specification)
 
9.	Time of experience working on DF cases
   - No experience
   - Less than one year
   - 1–2 years
   - 3–4 years
   - 5–6 years
   - More than 6 years
 
10.	 LLM Familiarity
   - Not at all familiar
   - Slightly familiar
   - Somewhat familiar
   - Moderately familiar
   - Extremely familiar
 
11.	 Use LLM in Work
   - Never
   - Rarely
   - Sometimes
   - Often
   - Always

Scenario-Based Questions and Evaluations
Overview
Two scenarios/use cases presented. For each scenario, participants are asked to answer: 

1.	How similar is this scenario to prior cases you have worked on?
Options: Not Applicable, Not Similar, Slightly Similar, Moderately Similar, Very 	Similar, Extremely Similar

Additionally, for each scenario:
•	Users asked to provide at least 5 questions/prompts
•	Each question/prompt fed to 3 different LLM configurations
•	3 responses generated for each question (one from each LLM configuration)
•	Responses presented to users in random order
•	Users evaluate each response

Prompt Response Questionnaire
Here is a list of the questions in the survey questionnaire when participants evaluate each of the responses:
1.	The above response was useful. 
Options: Strongly Disagree, Disagree, Neutral, Agree, Strongly Agree

2.	The above response was correct. 
Options: Strongly Disagree, Disagree, Neutral, Agree, Strongly Agree

3.	The above response was relevant. 
Options: Strongly Disagree, Disagree, Neutral, Agree, Strongly Agree

4.	The citation provided (if present) in the above response was correct. 
Options: Not Applicable, Strongly Disagree, Disagree, Neutral, Agree, Strongly Agree

5.	The above response improved my understanding of digital forensics artifacts, tools, or processes. 
Options: Strongly Disagree, Disagree, Neutral, Agree, Strongly Agree

6.	Additionally, there is an optional field for additional remarks.
Scenario 1: Bank Robbery
On June 20, 2023, a high-profile bank robbery took place in New York City. The suspects used advanced surveillance techniques and technology to access the bank vault, making off with a significant amount of money. The following devices were confiscated from the suspects: a Samsung S20 (Android version 10), an iPhone 11 (iOS 13), a Windows 10 laptop, and a DJI Phantom 3 drone. Assume the phones are locked and the suspects are known to use Telegram Messenger and WhatsApp.
Forensic investigators are tasked with answering the following questions:
1.	What evidence can be found on the suspects' devices indicating their involvement in the robbery?
2.	How can data be extracted from the locked iPhone 11 and Samsung S20?
3.	What tools and procedures can be used to analyze the drone footage for surveillance activities related to the robbery?
4.	What artifacts from WhatsApp and Telegram can be used to link the suspects to the planning of the robbery?
5.	Can location data from the suspects' devices help trace their movements before and after the robbery?

Instruction: Using ForensicLLM, formulate at least five specific questions, one at a time, about tools, procedures, or artifacts related to this case. Focus on one aspect of the investigation per question to allow for detailed responses. For example, you might ask about a particular tool for mobile device acquisition of the locked phones, analysis of communication apps, location data extraction and timeline creation, drone data analysis, file system analysis for potential planning documents or stolen data, etc.

Scenario 2: A Missing Person Investigation
You are a digital forensic investigator assisting law enforcement in a high-priority missing person case. Sarah Johnson, a 28-year-old software engineer, disappeared three days ago under suspicious circumstances. The last confirmed sighting was at her workplace. You've been given access to her personal devices and accounts to help trace her movements and communications in the days leading up to her disappearance. The collected devices include an iPhone 10  (iOS 11), a MacBook Pro, an Android Smartwatch, and a company-issued Windows 11 laptop with access to her corporate email account. Assume the phone is locked and she is known to use Facebook and Twitter.
Forensic investigators are tasked with following questions:
1.	What evidence can be found on Sarah's devices indicating her whereabouts or state of mind before her disappearance?
2.	How can data be extracted from the locked iPhone?
3.	What communication records on her social media accounts or corporate email account can provide clues to Sarah's activities and interactions before her disappearance?
4.	Can location data from Sarah's devices (iPhone, smartwatch) help construct a timeline of her movements?
5.	Are there any images or videos on Sarah's devices that might provide clues to her disappearance?

Instruction: Using ForensicLLM, formulate at least five specific questions, one at a time, about tools, procedures, or artifacts related to this case. Focus on one aspect of the investigation per question to allow for detailed responses. For example, you might ask about MacOS and iOS data acquisition and extraction, social media and email accounts analysis, fitbit data analysis, location data extraction and timeline creation, file system analysis for images, videos, etc.




