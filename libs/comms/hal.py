"""Nereus lib module: libs/comms/hal.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
import random
@dataclass
class Link: name:str; rssi_db:float
class CommsHAL:
    def __init__(self): self.links=['lte','lora','vhf']
    def scan(self): 
        return [Link(n, random.uniform(-100,-60)) for n in self.links]
