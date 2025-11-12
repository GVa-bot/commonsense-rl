import json
import sys

# python parse_web_amr.py <web json file>

fp=open(sys.argv[1], 'r')
obj=json.load(fp)
fp.close()

print(obj['sents'][0]['amr'])