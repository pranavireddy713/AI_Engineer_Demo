import re
import csv


# Known canonical AI companies
CANONICAL_ENTITIES = {
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "google": "Google",
    "google deepmind": "Google DeepMind",
    "microsoft": "Microsoft",
    "meta": "Meta",
    "nvidia": "NVIDIA",
    "hugging face": "Hugging Face",
    "huggingface": "Hugging Face",
    "cohere": "Cohere",
    "mistral ai": "Mistral AI",
    "mistral": "Mistral AI",
    "perplexity": "Perplexity",
    "perplexity ai": "Perplexity",
    "stability ai": "Stability AI",
    "scale ai": "Scale AI",
    "databricks": "Databricks",
    "xai": "xAI",
    "inflection ai": "Inflection AI",
    "character ai": "Character AI"
}


def normalize_name(name):

    name = name.lower().strip()

    # Remove punctuation
    name = re.sub(r"[^a-z0-9\s]", "", name)

    # Remove common company suffixes
    name = re.sub(
        r"\b(inc|incorporated|llc|ltd|limited|corp|corporation)\b",
        "",
        name
    )

    # Remove extra spaces
    name = re.sub(r"\s+", " ", name).strip()

    return name


def resolve_entity(raw_name):

    normalized = normalize_name(raw_name)

    # Direct match
    if normalized in CANONICAL_ENTITIES:

        return CANONICAL_ENTITIES[normalized]

    # Handle "open ai" → "OpenAI"
    if normalized == "open ai":

        return "OpenAI"

    return raw_name.strip()

def create_mapping_log():

    test_names = [
        "OpenAI",
        "OpenAI, Inc.",
        "Open AI",
        "Anthropic",
        "Anthropic, Inc.",
        "Google",
        "Google LLC",
        "HuggingFace",
        "Hugging Face",
        "Mistral AI",
        "Mistral, Inc.",
        "Scale AI",
        "Scale AI, Inc.",
        "Perplexity AI",
        "Perplexity, Inc."
    ]

    rows = []

    for raw_name in test_names:

        canonical_name = resolve_entity(raw_name)

        rows.append({
            "raw_name": raw_name,
            "canonical_name": canonical_name
        })

    filename = "data/output/entity_mapping_log.csv"

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "raw_name",
            "canonical_name"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(rows)

    print()
    print("==============================")
    print("ENTITY MAPPING LOG CREATED")
    print("==============================")
    print("Total mappings:", len(rows))
    print("Saved:", filename)


if __name__ == "__main__":
    create_mapping_log()
