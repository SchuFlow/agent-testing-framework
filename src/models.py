from langchain_aws import ChatBedrockConverse
from langchain_openai import AzureChatOpenAI
from config import BACKEND, AZURE_CONFIG, AWS_CONFIG


def create_llm():
    if BACKEND == "azure":
        return AzureChatOpenAI(
            azure_deployment=AZURE_CONFIG["deployment"],
            api_version=AZURE_CONFIG["api_version"],
            openai_api_key=AZURE_CONFIG["api_key"],
            temperature=0.8,
            max_retries=4,
        )

    if BACKEND == "aws_claude":
        return ChatBedrockConverse(
            model_id=AWS_CONFIG["model_id"],
            region_name=AWS_CONFIG["region"],
            endpoint_url=AWS_CONFIG["endpoint"],
            bedrock_api_key=AWS_CONFIG["api_key"],
            temperature=0.8,
        )

    raise ValueError(f"Unsupported backend: {BACKEND}")
