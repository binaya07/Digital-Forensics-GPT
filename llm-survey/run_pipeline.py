import time
from typing import Dict, Optional
from RAGPipeline import RAGPipeline

def get_model_responses(
    query: str,
    db_path: str = "vectorstore",
    base_model_name: str = "meta-llama/Meta-Llama-3.1-8B-Instruct",
    finetuned_model_checkpoint: str = "qlora-out-v5/checkpoint-1792",
    k: int = 10,
    max_new_tokens: int = 1024,
    temperature: float = 0.6,
    top_p: float = 0.9,
    show_logs: bool = False
) -> Dict[str, str]:
    """
    Get responses from three different model configurations:
    1. Base LLaMA model
    2. LLaMA model with RAG
    3. Fine-tuned LLaMA model with RAG

    Args:
        query (str): The input query.
        db_path (str): Path to the vector database.
        base_model_name (str): Name of the base LLaMA model.
        finetuned_model_checkpoint (str): Path to the fine-tuned model checkpoint.
        k (int): Number of documents to retrieve for RAG.
        max_new_tokens (int): Maximum number of new tokens to generate.
        temperature (float): Temperature for sampling.
        top_p (float): Top-p value for sampling.
        show_logs (bool): Whether to show logs during execution.

    Returns:
        Dict[str, str]: A dictionary containing responses from each model configuration.
    """
    responses = {}
    
    def run_model(pipeline: Optional[RAGPipeline], use_rag: bool) -> str:
        try:
            return pipeline.generate(
                query,
                use_rag=use_rag,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p
            )
        except Exception as e:
            if show_logs:
                print(f"Error occurred: {str(e)}")
            return f"An error occurred: {str(e)}"

    # 1. Base LLaMA model
    if show_logs:
        print("Running base LLaMA model...")
    base_pipeline = RAGPipeline(model_name=base_model_name, show_logs=show_logs)
    responses["base_llama"] = run_model(base_pipeline, use_rag=False)
    del base_pipeline

    # 2. LLaMA model with RAG
    if show_logs:
        print("Running LLaMA model with RAG...")
    rag_pipeline = RAGPipeline(db_path=db_path, model_name=base_model_name, k=k, show_logs=show_logs)
    responses["llama_rag"] = run_model(rag_pipeline, use_rag=True)
    del rag_pipeline

    # 3. Fine-tuned LLaMA model with RAG
    if show_logs:
        print("Running fine-tuned LLaMA model with RAG...")
    finetuned_pipeline = RAGPipeline(
        db_path=db_path,
        model_name=base_model_name,
        peft_checkpoint=finetuned_model_checkpoint,
        k=k,
        show_logs=show_logs
    )
    responses["finetuned_llama_rag"] = run_model(finetuned_pipeline, use_rag=True)
    del finetuned_pipeline

    return responses

# Example usage:
# responses = get_model_responses(
#     query="What artifacts can be extracted from a drone?",
#     # db_path="vectorstore",
#     # base_model_name="meta-llama/Meta-Llama-3-8B-Instruct",
#     # finetuned_model_checkpoint="qlora-out-v4/checkpoint-1792",
#     show_logs=True
# )

# for model, response in responses.items():
#     print(f"\n{model.upper()} RESPONSE:")
#     print(response)