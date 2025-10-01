import sys
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
print('Computed ROOT:', ROOT)
print('ROOT exists:', ROOT.exists())
print('ROOT listing:', os.listdir(ROOT))

sys.path.insert(0, str(ROOT))
print('Inserted ROOT into sys.path[0]')
print('sys.path[0]:', sys.path[0])

try:
    import api.price_service as ps
    print('Imported api.price_service ->', ps)
    print('price_service listing:', dir(ps))
except Exception as e:
    print('Import failed:', type(e), e)

try:
    # try relative import check
    import importlib.util
    spec = importlib.util.find_spec('api')
    print('find_spec(api):', spec)
    spec2 = importlib.util.find_spec('api.price_service')
    print('find_spec(api.price_service):', spec2)
except Exception as e:
    print('find_spec failed:', e)

print('Done')
