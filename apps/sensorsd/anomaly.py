
import statistics

def zscore_detect(values, z=3.0):
    if len(values)<5: return []
    mean = statistics.mean(values); st = statistics.pstdev(values) or 1e-9
    return [i for i,v in enumerate(values) if abs((v-mean)/st) >= z]
