#!/usr/bin/env python3
import socket
import argparse
import random
from typing import Tuple


def receive_common_info(conn: socket.socket) -> Tuple[int, int]:
    """Receive base and prime modulus from the client.

    Expects a single line of the form "<base> <prime>\n".
    """
    data = b""
    while not data.endswith(b"\n"):
        chunk = conn.recv(4096)
        if not chunk:
            break
        data += chunk

    decoded = data.decode().strip()
    base_str, prime_str = decoded.split()
    base = int(base_str)
    prime_modulus = int(prime_str)
    return base, prime_modulus


# Do NOT modify this function signature, it will be used by the autograder
def dh_exchange_server(server_address: str, server_port: int) -> Tuple[int, int, int, int]:
    """Run a Diffie-Hellman key exchange as the server.

    - Listens on (server_address, server_port)
    - Receives base and modulus from the client
    - Picks a private key and sends its public value
    - Receives the client's public value
    - Computes the shared secret

    Returns (base, modulus, private_key, shared_secret).
    """
    # Create a TCP server socket
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((server_address, server_port))
    server_sock.listen(1)

    try:
        conn, addr = server_sock.accept()
        try:
            # Receive base and modulus from the client
            base, modulus = receive_common_info(conn)

            # Generate server's private key
            private_key = random.randint(2, modulus - 2)

            # Compute server's public value: base^private_key mod modulus
            server_public = pow(base, private_key, modulus)

            # Send server's public value to the client
            conn.sendall(f"{server_public}\n".encode())

            # Receive client's public value
            data = b""
            while not data.endswith(b"\n"):
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk

            client_public_str = data.decode().strip()
            client_public = int(client_public_str)

            # Compute shared secret
            shared_secret = pow(client_public, private_key, modulus)

            return base, modulus, private_key, shared_secret

        finally:
            conn.close()
    finally:
        server_sock.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-a",
        "--address",
        default="127.0.0.1",
        help="The address the server will bind to.",
    )
    parser.add_argument(
        "-p",
        "--port",
        default=8000,
        type=int,
        help="The port the server will listen on.",
    )
    parser.add_argument(
        "--seed",
        dest="seed",
        type=int,
        help="Random seed to make the exchange deterministic.",
    )
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    base, modulus, secret, shared = dh_exchange_server(args.address, args.port)

    # Debug output so we can see the exchange results
    print("Base int is", base)
    print("Modulus is", modulus)
    print("Secret is", secret)
    print("Shared secret is", shared)


if __name__ == "__main__":
    main()