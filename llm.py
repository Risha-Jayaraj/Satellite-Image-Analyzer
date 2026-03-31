from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

tokenizer = AutoTokenizer.from_pretrained("microsoft/phi-2")
model = AutoModelForCausalLM.from_pretrained("microsoft/phi-2")

def generate_answer(caption, location, question):
    prompt = f"""
You are a satellite image analyst.

Image type: {caption}
Location: {location}

Question: {question}

Answer:
"""

    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_new_tokens=100)

    full_output = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Strict cleaning
    if "Answer:" in full_output:
        answer = full_output.split("Answer:")[-1]
    else:
        answer = full_output

    # Remove unwanted patterns
    answer = answer.split("Follow-up")[0]
    answer = answer.split("You are")[0]
    answer = answer.strip()

    return answer