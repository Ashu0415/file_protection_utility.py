import base64
import os


def transform_bytes(data: bytes, key: str) -> bytes:
    """Applies a key-based XOR transformation across byte data."""
    if not key:
        raise ValueError("Key cannot be empty.")
    key_bytes = key.encode("utf-8")
    return bytes(
        b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(data)
    )


def protect_file(input_path: str, key: str, output_path: str = None) -> str:
    """Converts a file into a protected format (.prot) using a key."""
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"File not found: {input_path}")

    if not output_path:
        output_path = f"{input_path}.prot"

    with open(input_path, "rb") as f:
        raw_data = f.read()

    obfuscated = transform_bytes(raw_data, key)
    protected_payload = base64.b64encode(obfuscated)

    with open(output_path, "wb") as f:
        f.write(protected_payload)

    return output_path


def restore_file(protected_path: str, key: str, output_path: str = None) -> str:
    """Restores a protected (.prot) file back to its readable form."""
    if not os.path.isfile(protected_path):
        raise FileNotFoundError(f"Protected file not found: {protected_path}")

    if not output_path:
        if protected_path.endswith(".prot"):
            base_name = protected_path[:-5]
            root, ext = os.path.splitext(base_name)
            output_path = f"{root}_restored{ext or '.txt'}"
        else:
            output_path = f"{protected_path}_restored"

    with open(protected_path, "rb") as f:
        encoded_data = f.read()

    try:
        obfuscated = base64.b64decode(encoded_data, validate=True)
    except Exception as exc:
        raise ValueError("Invalid or corrupted protected file format.") from exc

    restored_data = transform_bytes(obfuscated, key)

    with open(output_path, "wb") as f:
        f.write(restored_data)

    return output_path


def main():
    print("=== File Protection Utility ===")
    print("1. Protect a file")
    print("2. Restore a protected file")
    choice = input("Choose an option (1 or 2): ").strip()

    if choice == "1":
        file_path = input("Enter path to file to protect: ").strip()
        key = input("Enter protection key/passphrase: ").strip()
        try:
            saved_path = protect_file(file_path, key)
            print(f"[SUCCESS] Protected file saved to: {saved_path}")
        except Exception as err:
            print(f"[ERROR] {err}")

    elif choice == "2":
        prot_path = input("Enter path to protected file (.prot): ").strip()
        key = input("Enter protection key/passphrase: ").strip()
        try:
            restored_path = restore_file(prot_path, key)
            print(f"[SUCCESS] Restored file saved to: {restored_path}")
        except Exception as err:
            print(f"[ERROR] {err}")

    else:
        print("[ERROR] Invalid choice. Please enter 1 or 2.")


if __name__ == "__main__":
    main()
