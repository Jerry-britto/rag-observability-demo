from rag.config import get_openai, get_settings

openai = get_openai()
async def generate_embedding(text: str) -> list[float]:
    """Example function to test OpenAI connectivity."""
    global openai
    response = await openai.embeddings.create(input=[text], model=get_settings().embedding_model)
    return response.data[0].embedding

async def test_llm_generation(prompt: str) -> str:
    """Example function to test LLM generation."""
    global openai
    response = await openai.chat.completions.create(
        model=get_settings().openai_model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=50,
    )
    return response.choices[0].message.content.strip()

if __name__ == "__main__":
    import asyncio

    # test_text = "Hello, world!"
    # embedding = asyncio.run(generate_embedding(test_text))
    # print(f"Embedding for '{test_text}': {embedding[:5]}... (length: {len(embedding)})")
    print("Testing LLM generation...")
    test_prompt = "What is the capital of France?"
    llm_response = asyncio.run(test_llm_generation(test_prompt))
    print(f"LLM response for '{test_prompt}': {llm_response}")