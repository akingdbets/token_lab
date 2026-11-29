"""Load the exact prior validator for tests of immutable historical rounds."""
import subprocess,types
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
COMMIT='393cc3fc21d56f4430a406056713ab7a90867779'
def load():
 source=subprocess.check_output(['git','show',f'{COMMIT}:src/multiturn/scenario_v2.py'],cwd=ROOT,text=True)
 module=types.ModuleType('historical_scenario_v2')
 exec(compile(source,f'{COMMIT}:src/multiturn/scenario_v2.py','exec'),module.__dict__)
 return module.check_grounding_v2
