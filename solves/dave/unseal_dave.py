import sys, os
sys.path.insert(0, 'genesis_repo')
from genesis.vault import unseal
blob = "sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea10642924b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e"
for key in ["29081997", "19970829", "290897", "1997-08-29", "29081997"]:
    try:
        print(key, "=>", repr(unseal(blob, key)))
    except Exception as e:
        print(key, "FAIL", e)
