
from services.commsd.qos import QoSPolicy

def test_qos_limits_and_ds():
    q = QoSPolicy()
    sent = 0
    for i in range(30):
        if q.should_send("metrics.cpu"):
            sent += 1
    assert sent > 0 and sent <= 15  # por mps + downsampling
