from typing import List
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import LoraConfig, PeftModel
import torch
  
class RAGPipeline:
    def __init__(self, db_path: str = None, model_name: str = "meta-llama/Meta-Llama-3-8B-Instruct", peft_checkpoint:str = None, k: int = 10, show_logs = False):
        """
        Initializes the RAGPipeline class.

        Args:
            db_path (str): Path to the directory containing the vector database.
            model_name (str): Name of the language model to use.
            k (int): Number of documents to retrieve from the vector database.
            show_logs (bool): Whether to print logs during the pipeline execution.
        """
        self.db_path = db_path
        self.model_name = model_name
        self.k = k
        self.show_logs = show_logs
        self.embedding_model = self._get_embedding_model()
        if (db_path):
            self.vector_db = self._get_vector_db()
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Configuring model
        if peft_checkpoint:
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.bfloat16,
                # bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type='nf4'
                )

            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                low_cpu_mem_usage=True,
                quantization_config=quantization_config,
                torch_dtype=torch.float16,
                device_map='cuda'
                )

            self.model = PeftModel.from_pretrained(self.model, peft_checkpoint)
        else:
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name, torch_dtype=torch.bfloat16, device_map="cuda"
            )
            
        self.terminators = [
            self.tokenizer.eos_token_id,
            self.tokenizer.convert_tokens_to_ids("<|eot_id|>"),
        ]

    def _get_embedding_model(self):
        """
        Returns the embedding model used for document retrieval.
        """
        return HuggingFaceEmbeddings(
            model_name="WhereIsAI/UAE-Large-V1",
            model_kwargs={"device": "cuda"},
            encode_kwargs={"normalize_embeddings": False},
        )

    def _get_vector_db(self):
        """
        Returns the vector database used for document retrieval.
        """
        return Chroma(persist_directory=self.db_path, embedding_function=self.embedding_model)

    def _embedding_search(self, query: str) -> List:
        """
        Retrieves relevant documents from the vector database based on the query.

        Args:
            query (str): The input query.

        Returns:
            List: A list of retrieved documents.
        """
        if self.show_logs:
            print("Retrieving documents ...")
        retriever = self.vector_db.as_retriever(search_kwargs={"k": self.k})
        docs = retriever.invoke(query)
        return docs

    def _build_prompt(self, context: List, question: str) -> str:
        """
        Builds the prompt for the language model based on the retrieved documents and the query.

        Args:
            context (List): A list of retrieved documents.
            question (str): The input query.

        Returns:
            str: The constructed prompt for the language model.
        """
        
        print("Building context")
        
        instruction = "You will be asked questions related to digital forensics investigation. Your answer should be concise and only address the question. "
        instruction += "After providing your answer, append the following text at the end: This answer may include information from the following academic article:\nTitle:  TITLE\nAuthors: AUTHORS', where AUTHORS with the list of authors separated by commas, and TITLE with the title of the paper."
        # instruction += "Here is an example of the response."
        # instruction += "The findings contribute by providing a methodological framework for identifying and analyzing peeling chains in Bitcoin transactions, which are often used in mixing services for money laundering. This enhances the capabilities of digital forensic investigators to trace illicit financial flows and understand the behavior patterns associated with these activities, thus improving the effectiveness of cryptocurrency investigations (Gong et al., 2023). This answer may include information from the following academic article: Title: Analyzing the peeling chain patterns on the Bitcoin blockchain Authors:Y Gong, KP Chow, SM Yiu, HF Ting"
    
        if context:
            # prompt = "### INSTRUCTION: Use the following chunks of information to answer the question. Each chunk is extracted from an academic article. Your answer should be concise and only address the question. Your response should include the title and authors of the paper for the chunk you used to answer the question."
            chunks = "Start Chunks\n"
        else:
            chunks = ""
        for d in context:
            title = d.metadata["source_title"]
            authors = d.metadata["source_authors"]
            chunks += "CHUNK:\n"
            chunks += d.page_content
            chunks += "\n"
            chunks += f"Article Title: {title}\n"
            chunks += f"Article Authors: {authors}\n"
            chunks += "\n"
        if context:
            chunks += "End Chunks\n"
            
        prompt = f"Below is an instruction that describes a task, paired with an input that provides further context and a question. Write a response that appropriately completes the request. ### INSTRUCTION: {instruction} ### INPUT: {chunks} Question: {question}"
    
        return prompt

    def generate(self, query: str, use_rag: bool = True, max_new_tokens: int = 1024, do_sample: bool = True, temperature: float = 0.6, top_p: float = 0.9) -> str:
        """
        Generates a response for the given query using the language model and the retrieved documents.

        Args:
            query (str): The input query.
            use_rag (bool): Whether to use RAG with the model.
            max_new_tokens (int): The maximum number of new tokens to generate.
            do_sample (bool): Whether to use sampling during generation.
            temperature (float): The temperature value for sampling.
            top_p (float): The top-p value for sampling.

        Returns:
            str: The generated response.
        """
        if use_rag:
            context = self._embedding_search(query)
        else:
            context = []

        formatted_prompt = self._build_prompt(context, query)
        # sys_prompt = "You are a honest and helpful digital forensics investigation assistant."
        messages = [
            # {"role": "system", "content": sys_prompt},
            {"role": "user", "content": formatted_prompt},
        ]
        input_ids = self.tokenizer.apply_chat_template(
            messages, 
            add_generation_prompt=True, 
            return_tensors="pt"
        ).to(self.model.device)
        
        if self.show_logs:
            print("Generating response ...")

        outputs = self.model.generate(
            input_ids,
            max_new_tokens=max_new_tokens,
            eos_token_id=self.terminators,
            do_sample=do_sample,
            temperature=temperature,
            top_p=top_p
        )
        
        if self.show_logs:
            print("Decoding response ...")
            
        # Extract only the new tokens generated by the model
        response = outputs[0][input_ids.shape[-1]:]
        return self.tokenizer.decode(response, skip_special_tokens=True)

