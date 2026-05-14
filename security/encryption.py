from security.mpc_sp import SecurityEngine

class SPNEncryption:
    def __init__(self):
        self.engine = SecurityEngine()
        
    def encrypt_data(self, data):
        return self.engine.encrypt(data)
    
    def decrypt_data(self, encrypted_data):
        return self.engine.decrypt(encrypted_data)
