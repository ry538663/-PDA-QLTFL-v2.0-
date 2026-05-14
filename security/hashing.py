from security.mpc_sp import SecurityEngine

class MPCHashing:
    def __init__(self):
        self.engine = SecurityEngine()
        self.current_hash = b"0" * 16
        
    def generate_hash(self, data):
        self.current_hash = self.engine.miyaguchi_preneel_compress(data, self.current_hash)
        return self.current_hash.hex()
