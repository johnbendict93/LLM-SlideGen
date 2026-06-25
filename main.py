import tomllib
from chain_builder import load_secrets, generate_slide_data
from pptx_generator import generate_pptx

def run(topic, num_slides, num_bullets, theme, output_path):
    secrets = load_secrets()
    slides = generate_slide_data(topic, num_slides, num_bullets, secrets)
    generate_pptx(slides, output_path, theme)

if __name__ == "__main__":
    run(
        topic="Artificial Intelligence",
        num_slides=6,
        num_bullets=4,
        theme="Midnight Green",
        output_path="output.pptx"
    )