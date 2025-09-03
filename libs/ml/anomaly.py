"""Nereus lib module: libs/ml/anomaly.py. Auto-added docstring to improve coverage."""

import math
MU = {'imu_bias':0.0,'gnss_hdop':1.2,'bms_temp':36.0}
SIG={'imu_bias':0.02,'gnss_hdop':0.5,'bms_temp':2.0}
def score(sample: dict)->float:
    zs=0.0
    for k,v in sample.items():
        if k in MU and k in SIG and SIG[k]>0:
            zs += abs((float(v)-MU[k])/SIG[k])
    return float(1.0/(1.0+math.exp(-(zs-3.0))))
