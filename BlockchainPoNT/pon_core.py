import hashlib
import time
import threading
from datetime import datetime
import json
# Block structure according to the request
class Block:
    def __init__(self, index, proof_data, previous_hash, transactions=None):
        self.index = index
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.proof_of_traffic_data = proof_data
        self.previous_hash = previous_hash
        self.transactions = transactions if transactions is not None else []
        self.nonce = 0
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        # Hash based on all block contents for integrity
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "proof_data": self.proof_of_traffic_data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "transactions": self.transactions
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

# ProNetTra Blockchain
class ProNetTraChain:
    def __init__(self):
        self.chain = []
        self.unconfirmed_transactions = []
        self.block_reward = 150 # ProNetTra tokens
        self.mining_interval = 900 # 15 minutes in seconds
        
        # Start block by 0.01 and counting up
        self.create_genesis_block()
        
    def create_genesis_block(self):
        # Genesis block starts at 0.01
        genesis = Block(0.01, {"packets": 0, "bytes": 0}, "0000000000000000000000000000000000000000000000000000000000000000")
        self.chain.append(genesis)
        
    def get_latest_block(self):
        return self.chain[-1]
        
    def get_next_block_index(self):
        # Counting up in interval step by step 0.01
        return self.chain[-1].index + 0.01
        
    def add_new_block(self, proof_data):
        new_index = self.get_next_block_index()
        latest_hash = self.get_latest_block().hash
        
        # In a real chain, transactions would be confirmed and moved here
        block_transactions = self.unconfirmed_transactions 
        self.unconfirmed_transactions = [] # Clear transaction pool
        
        new_block = Block(new_index, proof_data, latest_hash, block_transactions)
        self.chain.append(new_block)
        return new_block

    def add_transaction(self, sender, recipient, amount):
        # Simulates adding a transaction to the pool
        transaction = {
            'sender': sender,
            'recipient': recipient,
            'amount': amount,
            'time': datetime.now().strftime("%H:%M:%S")
        }
        self.unconfirmed_transactions.append(transaction)
        return f"Transaction added to pool. Packets in Queue: {len(self.unconfirmed_transactions)}"

