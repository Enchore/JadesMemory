import argparse
import os
import sys
from .config import Config
from .query import MemoryView
from .dashboard import render
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--config",default=os.environ.get("JADESMEMORY_CONFIG"))
    parser.add_argument("command",choices=["status","dashboard"])
    args=parser.parse_args()
    if not args.config:parser.error("explicit configuration required")
    try:
        view=MemoryView(Config.load(args.config))
        if args.command=="dashboard":sys.stdout.write(render(view))
        else:
            import json
            print(json.dumps(view.status(),ensure_ascii=False))
        return 0
    except Exception:
        print("configuration_or_data_error",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
