import sys
from pathlib import Path
from pybatfish.client.session import Session

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

SNAPSHOT_DIR = str(Path(__file__).resolve().parent / "batfish_snapshot")

def run_batfish_check():
    bf = Session(host="localhost")
    bf.set_network("ai-net-lab")
    bf.init_snapshot(SNAPSHOT_DIR, name="candidate-v1", overwrite=True)

    # Детерминированный поиск битых ссылок в конфигурациях (стр. 85)
    undefined = bf.q.undefinedReferences().answer().frame()
    unused = bf.q.unusedStructures().answer().frame()

    print("=== 1. Batfish Undefined References (Deterministic) ===")
    if undefined.empty:
        print("No undefined references found.")
    else:
        print(undefined[["File_Name", "Ref_Name", "Context"]].to_string(index=False))

        prompt = (
            "You are a senior Cisco engineer. Batfish static analyzer found this broken reference "
            "in a candidate configuration before deployment:\n\n"
            f"{undefined[['File_Name', 'Ref_Name', 'Context']].to_string(index=False)}\n\n"
            "Explain the risk in 2 sentences and show the exact Cisco IOS fix."
        )
        print("\n=== 2. AI Risk Explanation (Grounded in Batfish output) ===")
        print(chat(prompt, temperature=0.0, max_tokens=200))

if __name__ == "__main__":
    run_batfish_check()
