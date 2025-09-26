import hashlib
import time
from typing import Optional, List

class PINHashCracker:
    def __init__(self):
        self.targets = {
            'A': '0110b96270248f746ecca06f1ce09746',  # Plain brute force
            'B': '8d4c531eb4b0f54df72aa6839abbeaec',  # Salt + brute force  
            'C': 'b20f8b0405b88e2b0b50eb3356d34ba7',  # Salt + KDF (3x)
            'D': '0110b96270248f746ecca06f1ce09746'   # Dictionary attack
        }
        
    def md5_hash(self, data: str) -> str:
        """Generate MD5 hash of input string"""
        return hashlib.md5(data.encode()).hexdigest()
    
    def format_pin(self, pin: int) -> str:
        """Format PIN with zero padding (6 digits)"""
        return f"{pin:06d}"
    
    def kdf_hash(self, salt_pin: str, rounds: int = 3) -> str:
        """Apply Key Derivation Function with multiple MD5 rounds"""
        current_hash = salt_pin
        for i in range(rounds):
            current_hash = self.md5_hash(current_hash)
        return current_hash
    
    def crack_plain_brute_force(self, target_hash: str) -> Optional[str]:
        """#1 Plain brute force attack - MD5(PIN)"""
        print(f"🔍 Starting plain brute force attack...")
        print(f"Target hash: {target_hash}")
        start_time = time.time()
        
        for pin in range(1000000):  # 000000 to 999999
            pin_str = self.format_pin(pin)
            hash_result = self.md5_hash(pin_str)
            
            if hash_result == target_hash:
                elapsed = time.time() - start_time
                print(f"✅ FOUND! PIN: {pin_str}")
                print(f"⏱️  Time taken: {elapsed:.2f} seconds")
                print(f"🧮 Attempts: {pin + 1}")
                return pin_str
                
            # Progress indicator
            if pin % 50000 == 0:
                print(f"Progress: {pin_str} ({(pin/1000000)*100:.1f}%)")
        
        print("❌ PIN not found in range")
        return None
    
    def crack_salt_brute_force(self, target_hash: str) -> Optional[tuple]:
        """#2 Salt + brute force - MD5(salt || PIN)"""
        print(f"🔍 Starting salt + brute force attack...")
        print(f"Target hash: {target_hash}")
        start_time = time.time()
        attempts = 0
        
        # Try each possible salt (0-9)
        for salt in range(10):
            salt_str = str(salt)
            print(f"Trying salt: {salt_str}")
            
            for pin in range(1000000):
                attempts += 1
                pin_str = self.format_pin(pin)
                salted_input = salt_str + pin_str
                hash_result = self.md5_hash(salted_input)
                
                if hash_result == target_hash:
                    elapsed = time.time() - start_time
                    print(f"✅ FOUND! Salt: {salt_str}, PIN: {pin_str}")
                    print(f"⏱️  Time taken: {elapsed:.2f} seconds")
                    print(f"🧮 Attempts: {attempts}")
                    return (salt_str, pin_str)
                    
                # Progress indicator
                if pin % 100000 == 0 and pin > 0:
                    print(f"  Progress: {pin_str} ({(pin/1000000)*100:.1f}%)")
        
        print("❌ PIN not found with any salt")
        return None
    
    def crack_salt_kdf(self, target_hash: str) -> Optional[tuple]:
        """#3 Salt + KDF (3 rounds) - h3 = MD5(MD5(MD5(salt || PIN)))"""
        print(f"🔍 Starting salt + KDF attack...")
        print(f"Target hash: {target_hash}")
        start_time = time.time()
        attempts = 0
        
        # Try each possible salt (0-9)
        for salt in range(10):
            salt_str = str(salt)
            print(f"Trying salt: {salt_str}")
            
            for pin in range(1000000):
                attempts += 1
                pin_str = self.format_pin(pin)
                salted_input = salt_str + pin_str
                
                # Apply KDF: h0 = salt||PIN, h1 = MD5(h0), h2 = MD5(h1), h3 = MD5(h2)
                hash_result = self.kdf_hash(salted_input, 3)
                
                if hash_result == target_hash:
                    elapsed = time.time() - start_time
                    print(f"✅ FOUND! Salt: {salt_str}, PIN: {pin_str}")
                    print(f"⏱️  Time taken: {elapsed:.2f} seconds")
                    print(f"🧮 Attempts: {attempts}")
                    
                    # Show the KDF process
                    print(f"🔧 KDF Process:")
                    print(f"   h0 = {salted_input}")
                    h1 = self.md5_hash(salted_input)
                    print(f"   h1 = MD5(h0) = {h1}")
                    h2 = self.md5_hash(h1)
                    print(f"   h2 = MD5(h1) = {h2}")
                    h3 = self.md5_hash(h2)
                    print(f"   h3 = MD5(h2) = {h3}")
                    
                    return (salt_str, pin_str)
                    
                # Progress indicator
                if pin % 100000 == 0 and pin > 0:
                    print(f"  Progress: {pin_str} ({(pin/1000000)*100:.1f}%)")
        
        print("❌ PIN not found with any salt")
        return None
    
    def crack_dictionary(self, target_hash: str, wordlist: List[str]) -> Optional[str]:
        """#4 Dictionary attack using provided wordlist"""
        print(f"🔍 Starting dictionary attack...")
        print(f"Target hash: {target_hash}")
        print(f"Wordlist size: {len(wordlist)} entries")
        start_time = time.time()
        
        for i, pin in enumerate(wordlist):
            pin = pin.strip()  # Remove whitespace
            hash_result = self.md5_hash(pin)
            
            if hash_result == target_hash:
                elapsed = time.time() - start_time
                print(f"✅ FOUND! PIN: {pin}")
                print(f"⏱️  Time taken: {elapsed:.2f} seconds")
                print(f"🧮 Position in wordlist: {i + 1}")
                return pin
                
            # Progress indicator
            if (i + 1) % 100 == 0:
                print(f"Progress: {i + 1}/{len(wordlist)} ({((i+1)/len(wordlist))*100:.1f}%)")
        
        print("❌ PIN not found in dictionary")
        return None
    
    def load_wordlist(self, filename: str = 'pinlist.txt') -> List[str]:
        """Load PIN wordlist from file"""
        try:
            with open(filename, 'r') as f:
                return f.readlines()
        except FileNotFoundError:
            print(f"❌ Wordlist file '{filename}' not found!")
            return []
    
    def run_all_attacks(self):
        """Run all 4 attack scenarios"""
        print("🚀 AFL-3 PIN Hash Cracking Assignment")
        print("=" * 50)
        
        # Attack #1: Plain brute force
        print("\n📋 Attack #1: Plain Brute Force")
        print("-" * 30)
        result1 = self.crack_plain_brute_force(self.targets['A'])
        
        # Attack #2: Salt + brute force
        print("\n📋 Attack #2: Salt + Brute Force")
        print("-" * 30)
        result2 = self.crack_salt_brute_force(self.targets['B'])
        
        # Attack #3: Salt + KDF
        print("\n📋 Attack #3: Salt + KDF (3 rounds)")
        print("-" * 30)
        result3 = self.crack_salt_kdf(self.targets['C'])
        
        # Attack #4: Dictionary attack
        print("\n📋 Attack #4: Dictionary Attack")
        print("-" * 30)
        wordlist = self.load_wordlist('pinlist.txt')
        if wordlist:
            result4 = self.crack_dictionary(self.targets['D'], wordlist)
        else:
            print("❌ Cannot perform dictionary attack without wordlist")
            result4 = None
        
        # Summary
        print("\n📊 RESULTS SUMMARY")
        print("=" * 50)
        print(f"Attack #1 (Plain): {'✅ ' + result1 if result1 else '❌ Failed'}")
        print(f"Attack #2 (Salt): {'✅ ' + str(result2) if result2 else '❌ Failed'}")
        print(f"Attack #3 (KDF): {'✅ ' + str(result3) if result3 else '❌ Failed'}")
        print(f"Attack #4 (Dict): {'✅ ' + result4 if result4 else '❌ Failed'}")

def main():
    """Main function to run the PIN cracker"""
    cracker = PINHashCracker()
    
    # You can run individual attacks or all at once
    print("Choose an option:")
    print("1. Run all attacks")
    print("2. Attack #1 only (Plain brute force)")
    print("3. Attack #2 only (Salt + brute force)")
    print("4. Attack #3 only (Salt + KDF)")
    print("5. Attack #4 only (Dictionary)")
    
    choice = input("Enter choice (1-5): ").strip()
    
    if choice == '1':
        cracker.run_all_attacks()
    elif choice == '2':
        cracker.crack_plain_brute_force(cracker.targets['A'])
    elif choice == '3':
        cracker.crack_salt_brute_force(cracker.targets['B'])
    elif choice == '4':
        cracker.crack_salt_kdf(cracker.targets['C'])
    elif choice == '5':
        wordlist = cracker.load_wordlist('pinlist.txt')
        if wordlist:
            cracker.crack_dictionary(cracker.targets['D'], wordlist)
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()