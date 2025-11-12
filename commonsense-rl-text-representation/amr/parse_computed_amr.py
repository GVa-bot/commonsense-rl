import pickle
import sys

# python parse_computed_amr.py <pkl file> <sentence number>
snt_num=int(sys.argv[2])
fp=open(sys.argv[1], 'rb')
obj=pickle.load(fp)
fp.close()

key = list(obj.keys())[snt_num]
print(obj[key][0])