
from pipeline.embed import build_index

if __name__ == "__main__":
    print("Building the vector index from data/raw/ ...")
    count = build_index()
    print(f"Done. Indexed {count} chunks into ./vectordb")
    print("You can now ask questions with:  python main.py \"your question\"")
