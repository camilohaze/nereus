import machine
import time
import ujson

# UART configuration (adjust TX/RX pins for your board)
uart = machine.UART(1, baudrate=115200, tx=17, rx=16)

def read_sensor():
    return {
        "mcu_id": "esp32_01",
        "sensor_type": "pressure_analog",
        "role": "pressure_internal",
        "channel": "CH0",
        "capsule": "C4",
        "position": "C4-LEFT-MID"
    }

time.sleep(2)  # Wait for host to be ready
sensor_info = read_sensor()
uart.write("<START>" + ujson.dumps(sensor_info) + "<END>\n")

# Optional loop to send real sensor values