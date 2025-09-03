"""Primary RIS implementation (consolidated). Import via libs.ris.api."""
"""Primary implementation of RIS. Import via libs.ris.api."""

from dataclasses import dataclass
@dataclass
class RISStatus: primary_ok:bool; secondary_ok:bool; audio_ok:bool; active:str; switched:bool
class RISHysteresis:
    def __init__(self, enter_db=-88, exit_db=-85):
        self.enter_db=enter_db; self.exit_db=exit_db; self.active='primary'
    def evaluate(self, p_db:float, s_db:float, a_snr:float)->RISStatus:
        p_ok = (p_db>self.exit_db) if self.active=='primary' else (p_db>self.enter_db)
        s_ok = (s_db>self.exit_db) if self.active=='secondary' else (s_db>self.enter_db)
        a_ok = a_snr>8
        switched=False
        if not p_ok and s_ok: 
            switched = (self.active!='secondary'); self.active='secondary'
        elif not p_ok and not s_ok and a_ok:
            switched = (self.active!='audio'); self.active='audio'
        elif p_ok:
            switched = (self.active!='primary'); self.active='primary'
        return RISStatus(p_ok,s_ok,a_ok,self.active,switched)
