import numpy as np
import hashlib

class SecurityEngine:
    def __init__(self, key="PDA-QLTFL-SECRET"):
        self.key = key.encode()
        self.s_box = list(range(256))
        np.random.seed(42)
        np.random.shuffle(self.s_box)
        
        self.p_box = list(range(256))
        np.random.shuffle(self.p_box)

    def miyaguchi_preneel_compress(self, message, prev_hash):
        """
        H_i = E(M_i, H_{i-1}) ^ H_{i-1} ^ M_i
        For simplicity, we use a custom XOR-based compression with a pseudo-random block cipher simulation.
        """
        # Ensure block sizes match (simulating 16-byte blocks)
        message = self._pad(message)
        prev_hash = self._pad(prev_hash)
        
        # Simulated encryption E(M_i, H_{i-1})
        encrypted = self._simulated_encrypt(message, prev_hash)
        
        # XOR operations
        result = bytearray()
        for i in range(len(encrypted)):
            result.append(encrypted[i] ^ prev_hash[i] ^ message[i])
            
        return bytes(result)

    def _simulated_encrypt(self, data, key):
        """Substitution-Permutation simulation"""
        result = bytearray(data)
        # Substitution
        for i in range(len(result)):
            result[i] = self.s_box[result[i]]
        
        # Permutation
        permuted = bytearray(len(result))
        for i in range(len(result)):
            permuted[self.p_box[i % 256] % len(result)] = result[i]
            
        return bytes(permuted)

    def _pad(self, data):
        if isinstance(data, str):
            data = data.encode()
        elif isinstance(data, (int, float)):
            data = str(data).encode()
            
        if len(data) < 16:
            data = data.ljust(16, b'\0')
        elif len(data) > 16:
            data = data[:16]
        return data

    def encrypt(self, data):
        """Full SPN Encryption"""
        if isinstance(data, str):
            data = data.encode()
        return self._simulated_encrypt(data, self.key)

    def decrypt(self, encrypted_data):
        """Full SPN Decryption (Reverse SPN)"""
        # Inverse P-box
        inv_p_box = [0] * 256
        for i, v in enumerate(self.p_box):
            inv_p_box[v] = i
            
        # Inverse S-box
        inv_s_box = [0] * 256
        for i, v in enumerate(self.s_box):
            inv_s_box[v] = i
            
        result = bytearray(len(encrypted_data))
        # Reverse Permutation
        for i in range(len(encrypted_data)):
            result[inv_p_box[i % 256] % len(encrypted_data)] = encrypted_data[i]
            
        # Reverse Substitution
        for i in range(len(result)):
            result[i] = inv_s_box[result[i]]
            
        return bytes(result)

if __name__ == "__main__":
    engine = SecurityEngine()
    msg = b"IIoT-Data-12345"
    h0 = b"Initial-Hash-000"
    
    h1 = engine.miyaguchi_preneel_compress(msg, h0)
    print(f"Compressed Hash: {h1.hex()}")
    
    enc = engine.encrypt(msg)
    print(f"Encrypted: {enc.hex()}")
    
    dec = engine.decrypt(enc)
    print(f"Decrypted: {dec.decode(errors='ignore')}")
