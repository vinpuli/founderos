# verify_output_saver.py
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from src.utils.output_saver import output_saver
from config.settings import settings

def test_save():
    print(f"SAVE_STAGES_OUTPUT: {settings.SAVE_STAGES_OUTPUT}")
    print(f"STAGES_OUTPUT_DIR: {settings.STAGES_OUTPUT_DIR}")
    print(f"STAGES_OUTPUT_FORMAT: {settings.STAGES_OUTPUT_FORMAT}")
    
    test_data = {
        "test_key": "test_value",
        "test_list": [1, 2, 3],
        "test_dict": {"a": 1, "b": 2},
        "current_stage": "test_stage"
    }
    
    print("Saving test output...")
    output_saver.save_stage_output("verify_test", test_data)
    print("Done. Check output/stages directory.")

if __name__ == "__main__":
    test_save()
