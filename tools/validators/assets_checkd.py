
import time, os, json
from tools.validators import assets_check

INTERVAL = int(os.environ.get("ASSETS_CHECK_INTERVAL_SEC","21600"))  # 6h

def main():
    print("[assets_checkd] cada", INTERVAL, "s")
    while True:
        try:
            assets_check.main()
        except Exception as e:
            print("[assets_checkd] error:", e)
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
