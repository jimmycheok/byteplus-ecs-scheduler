import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

import volcenginesdkcore
import volcenginesdkecs

AK = os.getenv("BYTEPLUS_AK")
SK = os.getenv("BYTEPLUS_SK")
REGION = os.getenv("BYTEPLUS_REGION")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(SCRIPT_DIR, "instances.txt")) as f:
    INSTANCE_IDS = [line.strip() for line in f if line.strip() and not line.startswith("#")]

configuration = volcenginesdkcore.Configuration()
configuration.ak = AK
configuration.sk = SK
configuration.region = REGION

volcenginesdkcore.Configuration.set_default(configuration)
api = volcenginesdkecs.ECSApi()

for instance_id in INSTANCE_IDS:
    try:
        req = volcenginesdkecs.StartInstancesRequest(instance_ids=[instance_id])
        resp = api.start_instances(req)
        print(f"[OK] Started {instance_id}")
    except Exception as e:
        print(f"[FAIL] {instance_id}: {e}")
