import sys, yaml, json
from jsonschema import validate
SCHEMA = {"type":"object","properties":{"hardware":{"type":"object"},"safety":{"type":"object"},"planner":{"type":"object"}}}
def main(path):
    with open(path,'r',encoding='utf-8') as f:
        data = json.load(f) if path.endswith('.json') else yaml.safe_load(f)
    validate(data, SCHEMA); print("OK:", path)
if __name__=='__main__':
    for p in sys.argv[1:]: main(p)
