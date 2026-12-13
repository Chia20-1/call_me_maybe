"""Inspect how the SDK tokenizes a few short strings."""


def main() -> None:
    from llm_sdk import Small_LLM_Model

    model = Small_LLM_Model()
    print(f"Vocabulary file: {model.get_path_to_vocab_file()}")
    decode = getattr(model, "decode", None)
    if not callable(decode):
        print("This SDK has no decode(); look up the IDs in the vocabulary file.")

    for text in ("Double the number 7.", "hello", " hello"):
        token_ids = model.encode(text).flatten().tolist()
        print(f"\nInput: {text!r}")
        print("position  token ID  decoded text")
        for position, token_id in enumerate(token_ids):
            decoded = repr(decode([token_id])) if callable(decode) else "—"
            print(f"{position:>8}  {token_id:>8}  {decoded}")


if __name__ == "__main__":
    main()
