"""Compare next-token logits for the same token in two contexts."""


def main() -> None:
    from llm_sdk import Small_LLM_Model

    model = Small_LLM_Model()
    decode = getattr(model, "decode", None)
    hello_id = model.encode(" hello").flatten().tolist()[0]

    for text in ("I waved and said", "The sum of 2 and 3 is"):
        ids = model.encode(text).flatten().tolist()
        logits = model.get_logits_from_input_ids(ids)
        best_id = max(range(len(logits)), key=logits.__getitem__)

        print(f"\nContext: {text!r}")
        print(f"Score for ' hello' (ID {hello_id}): {logits[hello_id]:.3f}")
        print(f"Highest-scoring ID: {best_id} ({logits[best_id]:.3f})")
        if callable(decode):
            print(f"Decoded next token: {decode([best_id])!r}")


if __name__ == "__main__":
    main()
