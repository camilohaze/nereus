"""Nereus lib module: libs/mission/fsm.py. Auto-added docstring to improve coverage."""

from enum import Enum, auto
class State(Enum): IDLE=auto(); PREFLIGHT=auto(); LAUNCH=auto(); CRUISE=auto(); SURVEY=auto(); RETURN=auto(); DOCK=auto(); POSTFLIGHT=auto()
class MissionFSM:
    def __init__(self): self.state=State.IDLE
    def event(self, evt:str):
        s=self.state
        if s==State.IDLE and evt=='prepare': s=State.PREFLIGHT
        elif s==State.PREFLIGHT and evt=='go': s=State.LAUNCH
        elif s==State.LAUNCH: s=State.CRUISE
        elif s==State.CRUISE and evt=='start_survey': s=State.SURVEY
        elif evt=='return': s=State.RETURN
        elif s==State.RETURN and evt=='dock': s=State.DOCK
        elif s==State.DOCK: s=State.POSTFLIGHT
        self.state=s; return s
