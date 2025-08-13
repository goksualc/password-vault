import json, os, getpass, hashlib, base64, secrets
from typing import Dict, Any

VAULT_FILE = "vault.json"

# ===== Utils =====
def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def load_vault() -> Dict[str, Any]:
    if not os.path.exists(VAULT_FILE):
        return {"master_hash": None, "entries": []}
    with open(VAULT_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_vault(data: Dict[str, Any]) -> None:
    with open(VAULT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def setup_or_authenticate() -> str:
    data = load_vault()
    if not data["master_hash"]:
        print("No master password set. Let's create one.")
        while True:
            p1 = getpass.getpass("Set master password: ")
            p2 = getpass.getpass("Confirm master password: ")
            if p1 and p1 == p2:
                data["master_hash"] = sha256_hex(p1)
                save_vault(data)
                print("Master password set.\n")
                return p1
            print("Passwords don't match. Try again.\n")
    else:
        for _ in range(3):
            p = getpass.getpass("Master password: ")
            if sha256_hex(p) == data["master_hash"]:
                print("Authenticated.\n")
                return p
            else:
                print("Wrong password.")
        raise SystemExit("Too many failed attempts.")

# ===== Crypto Layer =====
try:
    from cryptography.fernet import Fernet
    HAS_FERNET = True
except Exception:
    HAS_FERNET = False

def derive_key_bytes(master_password: str) -> bytes:
    return hashlib.sha256(master_password.encode("utf-8")).digest()

def get_cipher_funcs(master_password: str):
    key_bytes = derive_key_bytes(master_password)

    if HAS_FERNET:
        fkey = base64.urlsafe_b64encode(key_bytes)
        f = Fernet(fkey)

        def encrypt(plaintext: str) -> Dict[str, str]:
            token = f.encrypt(plaintext.encode("utf-8"))
            return {"mode": "fernet", "cipher": base64.b64encode(token).decode(), "nonce": None}

        def decrypt(entry: Dict[str, str]) -> str:
            token = base64.b64decode(entry["cipher"].encode())
            return f.decrypt(token).decode("utf-8")

        return encrypt, decrypt

    print("[WARN] cryptography package not found. Using educational XOR fallback (NOT for production).")

    def keystream(nonce: bytes, length: int) -> bytes:
        out = bytearray()
        counter = 0
        while len(out) < length:
            counter_bytes = counter.to_bytes(4, "big")
            block = hashlib.blake2s(key_bytes + nonce + counter_bytes).digest()
            out.extend(block)
            counter += 1
        return bytes(out[:length])

    def encrypt(plaintext: str) -> Dict[str, str]:
        pt = plaintext.encode("utf-8")
        nonce = secrets.token_bytes(16)
        ks = keystream(nonce, len(pt))
        ct = bytes([a ^ b for a, b in zip(pt, ks)])
        return {
            "mode": "xor",
            "cipher": base64.b64encode(ct).decode(),
            "nonce": nonce.hex()
        }

    def decrypt(entry: Dict[str, str]) -> str:
        ct = base64.b64decode(entry["cipher"].encode())
        nonce = bytes.fromhex(entry["nonce"])
        ks = keystream(nonce, len(ct))
        pt = bytes([a ^ b for a, b in zip(ct, ks)])
        return pt.decode("utf-8")

    return encrypt, decrypt

# ===== CRUD =====
def menu():
    print("1) Add password")
    print("2) View passwords")
    print("3) Delete password")
    print("4) Exit")

def add_password(master_password: str):
    data = load_vault()
    enc, _ = get_cipher_funcs(master_password)

    site = input("Site/App: ").strip()
    username = input("Username: ").strip()
    password = getpass.getpass("Password: ").strip()

    blob = enc(password)
    data["entries"].append({
        "site": site,
        "username": username,
        "cipher": blob["cipher"],
        "nonce": blob["nonce"],
        "mode": blob["mode"]
    })
    save_vault(data)
    print("Saved.\n")

def view_passwords(master_password: str):
    data = load_vault()
    _, dec = get_cipher_funcs(master_password)

    if not data["entries"]:
        print("(No entries)\n")
        return
    for i, e in enumerate(data["entries"], 1):
        try:
            pwd = dec(e)
        except Exception:
            pwd = "(decrypt error)"
        print(f"{i}. {e['site']} | {e['username']} | {pwd}")
    print()

def delete_password():
    data = load_vault()
    if not data["entries"]:
        print("(No entries)\n")
        return
    for i, e in enumerate(data["entries"], 1):
        print(f"{i}. {e['site']} | {e['username']}")
    try:
        idx = int(input("Index to delete: "))
        assert 1 <= idx <= len(data["entries"])
    except Exception:
        print("Invalid index.\n")
        return
    removed = data["entries"].pop(idx - 1)
    save_vault(data)
    print(f"Deleted: {removed['site']} | {removed['username']}\n")

# ===== Main =====
if __name__ == "__main__":
    master = setup_or_authenticate()
    while True:
        menu()
        choice = input("Select: ").strip()
        if choice == "1":
            add_password(master)
        elif choice == "2":
            view_passwords(master)
        elif choice == "3":
            delete_password()
        elif choice == "4":
            print("Bye!")
            break
        else:
            print("Unknown option.\n")
