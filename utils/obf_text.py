import base64


def _k() -> bytes:
    # Key is derived and split to avoid obvious plain-text edits.
    a = b"k9Qp"
    b = b"#7!aZ"
    return a + b


def _xor(data: bytes, key: bytes) -> bytes:
    return bytes([data[i] ^ key[i % len(key)] for i in range(len(data))])


def reveal(parts: list[str]) -> str:
    """
    Reconstruct an obfuscated UTF-8 string from base64 chunks.
    This is not cryptographic protection; it is intentional obfuscation.
    """
    blob = base64.b64decode("".join(parts).encode("ascii"))
    plain = _xor(blob, _k())
    return plain.decode("utf-8")

