#!/usr/bin/env python3
"""A16 didactic boundary truth tables + asynchronous transaction trace.
Not production firmware or proof of electrical safety. Acceptance predefined:
release only when ALL independent physical proofs are true, including docking;
start only when all operational preconditions true, separate from door release;
no grant replay during a boot, lost network blocks new session, stale or duplicate
server acknowledgement doesn't establish physical success, power loss requires
supervised recovery rather than auto-motion, no transactional persistence.
"""
from itertools import product
from dataclasses import dataclass, field

# Boolean truth table is deliberately independent of the fault-tree benchmark.
# 'proof' means independent physical evidence, not a command or assumed sensor.
def release(p):
    return p['stop'] and p['power_off'] and p['dock'] and p['pressure_relief'] and p['load_retained'] and p['barrier'] and p['fresh']

def start(p):
    return p['guard_locked'] and p['zone_clear'] and p['reset'] and p['new_command'] and p['online'] and p['authorization_fresh'] and p['load_valid'] and p['feedback_ok']

def table(keys, f):
    c=0; mutants=0
    for bits in product((False, True),repeat=len(keys)):
        p=dict(zip(keys,bits)); val=f(p)
        assert val == (sum(bits)==len(keys)); c+=int(val)
    # Ignoring each input authorizes an otherwise invalid state.
    for ignored in keys:
        p=dict.fromkeys(keys,True); p[ignored]=False
        aggressive=all(v for k,v in p.items() if k!=ignored)
        assert aggressive and not f(p); mutants+=1
    return 2**len(keys),c,mutants
print('Release',table(('stop','power_off','dock','pressure_relief','load_retained','barrier','fresh'),release))
print('Start',table(('guard_locked','zone_clear','reset','new_command','online','authorization_fresh','load_valid','feedback_ok'),start))
@dataclass
class Controller:
    online:bool=True
    ready:bool=False
    grant: str|None=None
    consumed: str|None=None # volatile, never stored; server ensures one-time token across boot
    spent: set[str]=field(default_factory=set) # process-local denial cache, not persisted
    moving:bool=False
    physical_done:bool=False
    server_acked:bool=False
    recovery:bool=True
    def reset(self, physical_evidence, operator_authorized, server_reconciled):
        self.ready=physical_evidence and operator_authorized and server_reconciled and self.online and not self.moving
        self.recovery=not self.ready
    def authorize(self, token, authenticated):
        if not (self.online and authenticated and self.ready and not self.recovery and self.grant is None and token not in self.spent):
            return False
        self.grant=token; return True
    def launch(self, token, hw_permit):
        if not (self.ready and self.online and not self.recovery and hw_permit and token==self.grant and token not in self.spent and token is not None): return False
        self.consumed=token; self.spent.add(token); self.grant=None; self.moving=True; self.ready=False; self.physical_done=False; self.server_acked=False; return True
    def physical_result(self, token, positive_proof):
        if positive_proof and token==self.consumed and self.moving:
            self.moving=False; self.physical_done=True; return True
        return False
    def acknowledge(self, token, authenticated):
        if not (self.online and authenticated and token==self.consumed and self.physical_done and not self.recovery): return False
        self.server_acked=True; return True
    def disconnect(self):
        self.online=False; self.ready=False; self.grant=None
        # No new command; hardware safety independent. Await safe local stop or completion.
    def power_loss(self):
        self.online=False; self.ready=False; self.grant=None; self.consumed=None; self.spent.clear(); self.moving=False
        self.physical_done=False; self.server_acked=False; self.recovery=True

c=Controller()
assert not c.authorize('boot-1:A',True) # no manual recovery
c.reset(True,True,True)
assert c.authorize('boot-1:A',True) and c.launch('boot-1:A',True)
assert not c.launch('boot-1:A',True)
assert not c.acknowledge('boot-1:A',True) # no physical proof yet
assert not c.physical_result('stale',True)
c.disconnect()
assert not c.authorize('boot-1:B',True)
assert c.physical_result('boot-1:A',True) # local safe completion, not a transaction ACK
assert not c.acknowledge('boot-1:A',True)
c.online=True
assert not c.acknowledge('stale',True)
assert c.acknowledge('boot-1:A',True)
c.reset(True,True,True)
assert not c.authorize('boot-1:A',True) # earlier grant denied while same boot
assert c.authorize('boot-1:B',True) and c.launch('boot-1:B',True)
assert c.physical_result('boot-1:B',True) and c.acknowledge('boot-1:B',True)
c.reset(True,True,True)
assert not c.authorize('boot-1:A',True) # not just last consumed token
c.power_loss(); c.online=True
assert not c.launch('boot-1:A',True)
assert not c.authorize('boot-1:A',True) # physical recovery required
assert not c.acknowledge('boot-1:A',True)
c.reset(True,True,False)
assert not c.authorize('boot-2:B',True) # reconciliation unavailable
c.reset(True,True,True)
# Server MUST reject spent grant after reboot; client cannot prove without server state.
assert c.authorize('boot-2:B',True)
assert not c.launch('boot-2:B',False) # hardware interlock still blocks independently
print('Asynchronous directed trace: assertions passed; server one-time grant and authentic transport are assumptions; post-reboot spent token rejection is server requirement, not proven here.')
