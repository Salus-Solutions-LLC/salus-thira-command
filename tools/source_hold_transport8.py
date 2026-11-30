"""Proposed explicit 8,000,000-byte transport cap; logical source scope unchanged."""
import types

MAX_ENVELOPE=8_000_000
MAX_PLAINTEXT=48*1024*1024

def bounded_function(function,limit):
    namespace=dict(function.__globals__);namespace['MAX_ENVELOPE']=limit
    return types.FunctionType(function.__code__,namespace,function.__name__,function.__defaults__,function.__closure__)

class TransportManifest:
    MAX_ENVELOPE=MAX_ENVELOPE
    def __init__(self,original):
        if type(original.MAX_ENVELOPE)is not int or original.MAX_ENVELOPE!=3_200_000 or original.MAX_PLAINTEXT!=MAX_PLAINTEXT:
            raise ValueError('ENVELOPE_SCOPE')
        self.original=original
        # The old function already constructs the whole ciphertext before its guard.
        # Calculate that same value to report its size, then enforce the new file cap
        # before returning bytes or attempting retention. The input cap stays 48 MiB.
        self.calculate=bounded_function(original.seal,MAX_PLAINTEXT*2)
        self.retain_private=bounded_function(original.retain_private,MAX_ENVELOPE)
        self.open_envelope=bounded_function(original.open_envelope,MAX_ENVELOPE)
    def __getattr__(self,key):return getattr(self.original,key)
    def seal(self,payload,public_key,binding):
        envelope=self.calculate(payload,public_key,binding)
        print('SOURCE_HOLD_ENCRYPTED_CANDIDATE_BYTES='+str(len(envelope)),flush=True)
        print('SOURCE_HOLD_ENCRYPTED_LIMIT_BYTES='+str(MAX_ENVELOPE),flush=True)
        if len(envelope)>MAX_ENVELOPE:raise ValueError('ENCRYPTED_TRANSPORT_BOUND')
        return envelope
