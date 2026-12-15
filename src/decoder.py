from llm_sdk import Small_LLM_Model


class Decoder():
    """
    """
    def __init__(self) -> None:
        pass

    def generate_greedy(
        model: Small_LLM_Model,
        prompt: str,
        max_new_tokens: int = 3,
    ) -> str:
        input_ids = model.encode(prompt).flatten().tolist()
        prompt_length = len(input_ids)

        for _ in range(max_new_tokens):
            logits = model.get_logits_from_input_ids(input_ids)
            next_id = max(range(len(logits)), key=logits.__getitem__)
            input_ids.append(next_id)

        return model.decode(input_ids[prompt_length:])

    